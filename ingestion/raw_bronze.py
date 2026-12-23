"""Estado de execução da DAG Raw → Bronze no lake-dev."""

import argparse
import json
import os
import re
import sqlite3
from contextlib import closing, contextmanager
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from ingestion import bronze_bootstrap as bronze
from ingestion import bronze_merge, raw_history
from ingestion import raw_pilot as raw
from ingestion.airflow_metrics import measure_batch


class RunRejected(ValueError):
    """Parâmetro inválido ou execução impedida por estado pendente."""


def validate_params(params):
    required = ("start_date", "end_date", "max_pages")
    optional = ("csv_object", "csv_sha256")
    if set(params).difference((*required, *optional)) or not all(key in params for key in required):
        raise RunRejected("Informe datas inicial e final e limite de páginas da janela")
    values = {key: params.get(key) for key in (*required, *optional)}
    try:
        dates = [values["start_date"], values["end_date"]]
        if not all(isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value)
                   for value in dates):
            raise ValueError
        start, end = map(date.fromisoformat, dates)
    except ValueError:
        raise RunRejected("Datas devem ser válidas no formato AAAA-MM-DD") from None
    if start > end:
        raise RunRejected("Data inicial deve preceder ou coincidir com a data final")
    limit = values["max_pages"]
    if type(limit) is not int or limit < 1:
        raise RunRejected("Limite de páginas deve ser um inteiro positivo")
    name, digest = values["csv_object"], values["csv_sha256"]
    if name is not None or digest is not None:
        if (not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.csv", name)
                or not isinstance(digest, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", digest)):
            raise RunRejected("Informe juntos o nome do objeto CSV e seu SHA-256")
        values["csv_sha256"] = digest.lower()
    if os.getenv("APP_ENV", "dev") != "dev" or os.getenv("MINIO_BUCKET_DEV") != "lake-dev":
        raise RunRejected("A DAG exige APP_ENV=dev e MINIO_BUCKET_DEV=lake-dev")
    return values


@contextmanager
def locked_state(state):
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.name == "posix" and state.stat().st_mode & 0o077:
        raise RunRejected("Use um volume de estado privativo (modo 0700)")
    # O lease fica aberto entre tarefas de I/O e commits no banco de progresso.
    with closing(sqlite3.connect(state / "lease.sqlite3", timeout=0)) as lease:
        try:
            lease.execute("BEGIN EXCLUSIVE")
        except sqlite3.OperationalError as exc:
            if exc.sqlite_errorcode != sqlite3.SQLITE_BUSY:
                raise
            raise raw.SourceError("Outra tarefa está usando o estado Raw → Bronze") from None
        with closing(sqlite3.connect(state / "runs.sqlite3")) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, config TEXT NOT NULL, "
                "prefixes TEXT NOT NULL, stage TEXT NOT NULL, result TEXT)"
            )
            yield db


def get_run(db, run_id, config, step):
    row = db.execute("SELECT config, prefixes, stage, result FROM runs WHERE id = ?", (run_id,)).fetchone()
    if row is not None:
        reserved, prefixes, stage, result = row
        if stage == "cancelled":
            raise RunRejected("A execução foi encerrada antes do MERGE")
        if json.loads(reserved) != config:
            raise RunRejected("Parâmetros divergem dos reservados para esta execução")
        return json.loads(prefixes), stage, json.loads(result) if result is not None else None
    if step != "prepare":
        raise RunRejected("Execute a preparação da DAG antes de gravar dados")
    if db.execute("SELECT 1 FROM runs WHERE stage IN ('reserved', 'merging') LIMIT 1").fetchone():
        raise RunRejected("Há um lote pendente. Retome a execução anterior antes de abrir outra")
    prefixes = {"contratos": raw.new_prefix("contratos")}
    if config["csv_object"] is not None:
        prefixes["unidades"] = raw.new_prefix("unidades")
    with db:
        db.execute(
            "INSERT INTO runs VALUES (?, ?, ?, 'reserved', NULL)",
            (run_id, json.dumps(config), json.dumps(prefixes)),
        )
    return prefixes, "reserved", None


def source_origin(config, source):
    if source == "unidades":
        return {"source": "s3_publico", "object": config["csv_object"], "sha256": config["csv_sha256"]}
    window = tuple(date.fromisoformat(config[key]) for key in ("start_date", "end_date"))
    return {"source": "api_ceara", "mode": "signature_window", "max_pages": config["max_pages"],
            **window_bounds(window)}


def window_bounds(window):
    dates = raw.window_params(window)
    return {"start": dates["data_assinatura_inicio"], "end": dates["data_assinatura_fim"]}


def read_manifest(client, prefix, source, expected_origin):
    manifest = raw_history.manifest_reader(client, prefix)
    if manifest is None:
        return None
    match = bronze_merge.MANIFEST_PATH.fullmatch(prefix + "_manifest.json")
    if (match is None or match[1] != source or manifest["batch_id"] != match[2]
            or manifest["source"] != source or manifest["status"] != "complete"
            or manifest["format"] != "parquet" or manifest["payload_column"] != "payload_json"
            or any(manifest["provenance"].get(key) != value for key, value in expected_origin.items())):
        raise RunRejected("O manifesto reservado diverge da origem ou dos parâmetros do lote")
    return manifest


def capture(db, state, run_id, config, prefixes, events, *, allow_capture):
    client = raw.dev_client()
    manifests = {}
    for source, prefix in prefixes.items():
        with measure_batch(events, "captura", source, prefix, config) as sample:
            origin = source_origin(config, source)
            manifest = read_manifest(client, prefix, source, origin)
            sample["reused"] = manifest is not None
            if manifest is None:
                if not allow_capture:
                    raise RunRejected("Manifesto desapareceu após o início do MERGE")
                if client.list_objects_v2(Bucket=raw_history.BUCKET, Prefix=prefix, MaxKeys=1).get("KeyCount", 0):
                    # Um Parquet órfão nunca é anexado à nova tentativa.
                    prefix = prefixes[source] = sample["prefix"] = raw.new_prefix(source)
                    with db:
                        db.execute("UPDATE runs SET prefixes = ? WHERE id = ?", (json.dumps(prefixes), run_id))
                with TemporaryDirectory(prefix="dlt-", dir=state) as folder:
                    opts = {"prefix": prefix, "pipelines_dir": folder}
                    if source == "contratos":
                        window = tuple(date.fromisoformat(config[key]) for key in ("start_date", "end_date"))
                        raw.run(source, window=window, max_pages=config["max_pages"], **opts)
                    else:
                        raw.run(source, csv_object=config["csv_object"], csv_sha256=config["csv_sha256"], **opts)
                manifest = read_manifest(client, prefix, source, origin)
                if manifest is None:
                    raise raw.SourceError("Manifesto ausente após a captura")
            sample.update(rows=manifest["extracted_rows"], pages=manifest.get("pages"))
            manifests[source] = {"manifest": prefix + "_manifest.json", "rows": manifest["extracted_rows"]}
    return manifests


def merge(db, state, run_id, config, prefixes, events):
    client = raw.dev_client()
    for source, prefix in prefixes.items():
        with measure_batch(events, "manifesto", source, prefix, config):
            if read_manifest(client, prefix, source, source_origin(config, source)) is None:
                raise raw.SourceError("Manifesto reservado ausente antes do MERGE")
    with db:
        db.execute("UPDATE runs SET stage = 'merging' WHERE id = ?", (run_id,))
    result = {}
    for source, prefix in prefixes.items():
        with measure_batch(events, "merge", source, prefix, config) as sample:
            result[source] = bronze_merge.run(prefix + "_manifest.json", state)
            sample.update(result[source])
    if "unidades" not in prefixes:
        with measure_batch(events, "referencia", "unidades", "", config) as sample:
            _, _, options = bronze.storage_clients()
            table = bronze.DeltaTable(f"{bronze.BRONZE}/unidades", storage_options=options)
            result["unidades"] = {"version_after": table.version(), "reused": True}
            sample.update(result["unidades"])
    return result


def state_directory():
    state = Path(raw.required("AIRFLOW_RAW_BRONZE_STATE_DIR")).resolve()
    if state.is_relative_to(Path(__file__).resolve().parents[1]):
        raise RunRejected("Mantenha o estado da DAG fora do repositório")
    return state


def run_step(step, run_id, params, *, events=None):
    config = validate_params(params)
    events = [] if events is None else events
    state = state_directory()
    with locked_state(state) as db:
        prefixes, stage, completed = get_run(db, run_id, config, step)
        if completed is not None:
            return completed
        if step == "prepare":
            return {"sources": list(prefixes), "start_date": config["start_date"], "end_date": config["end_date"]}
        if step == "raw":
            return capture(db, state, run_id, config, prefixes, events, allow_capture=stage == "reserved")
        if step == "bronze":
            result = merge(db, state, run_id, config, prefixes, events)
            with db:
                db.execute("UPDATE runs SET stage = 'done', result = ? WHERE id = ?", (json.dumps(result), run_id))
            return result
        raise RunRejected("Etapa desconhecida")


def cancel_before_merge(run_id):
    with locked_state(state_directory()) as db, db:
        saved = db.execute("UPDATE runs SET stage = 'cancelled' WHERE id = ? AND stage = 'reserved'", (run_id,))
        if saved.rowcount != 1:
            raise RunRejected("Só é possível encerrar um lote pendente que ainda não iniciou o MERGE")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Encerra um lote pendente antes do MERGE")
    parser.add_argument("--cancel-before-merge", required=True, metavar="RUN_ID")
    try:
        cancel_before_merge(parser.parse_args().cancel_before_merge)
    except (raw.SourceError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    print("Execução encerrada. Nenhum objeto foi removido.")
