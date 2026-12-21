"""Aplica um manifesto Raw completo à tabela Bronze existente no lake-dev."""

import argparse
import json
import os
import re
import sqlite3
import tempfile
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from deltalake import DeltaTable

from ingestion import bronze_bootstrap as bronze
from ingestion import raw_history as history
from ingestion import raw_pilot as raw

MANIFEST_PATH = re.compile(
    r"raw/year=[0-9]{4}/month=[0-9]{2}/day=[0-9]{2}/"
    r"source=(contratos|unidades)/batch=([0-9a-f]{32})/_manifest\.json"
)


def stage_manifest(client, fs, prefix, source, batch_id, manifest, work):
    if manifest is None or (
        manifest["status"] != "complete" or manifest["source"] != source
        or manifest["batch_id"] != batch_id or manifest["format"] != "parquet"
        or manifest["payload_column"] != "payload_json"
    ):
        raise raw.SourceError("Manifesto Raw ausente, incompleto ou incompatível")
    origin = manifest["provenance"]
    if source == "contratos":
        if origin.get("source") != "api_ceara":
            raise raw.SourceError("Origem inválida para contratos")
        if origin.get("mode") == "historical_window" and not (
            origin.get("inventory_id") and origin.get("capture_completed_at_utc")
        ):
            raise raw.SourceError("Manifesto histórico sem inventário ou observação")
    elif (origin.get("source") != "s3_publico" or not origin.get("object")
          or not re.fullmatch(r"[0-9a-f]{64}", origin.get("sha256", ""))):
        raise raw.SourceError("Origem ou hash inválido para o cadastro")
    stamp = bronze.observed_at(manifest)
    loaded = datetime.now(UTC)
    path = work / "batch.parquet"
    keys = bronze.KEYS[source]
    schema = bronze.schema(source)
    total = 0
    seen_files = set()
    with closing(sqlite3.connect(work / "keys.sqlite3")) as db, pq.ParquetWriter(path, schema) as out:
        db.execute("CREATE TABLE keys (id TEXT PRIMARY KEY) WITHOUT ROWID")
        for file in manifest["files"]:
            name = file["key"]
            if name in seen_files:
                raise raw.SourceError("Parquet repetido no manifesto")
            seen_files.add(name)
            rows = []
            for payload in history.manifest_payloads(client, fs, prefix, {"files": [file]}):
                record = json.loads(payload)
                values = bronze.key_values(source, record)
                try:
                    db.execute("INSERT INTO keys VALUES (?)", (history.json_text(values),))
                except sqlite3.IntegrityError:
                    raise raw.SourceError("Chave repetida no lote Raw") from None
                rows.append({
                    **dict(zip(keys, values, strict=True)), "payload_json": payload,
                    "_inventory_id": origin.get("inventory_id"), "_source_file": name,
                    "_batch_id": batch_id, "_record_hash": bronze.payload_hash(history.json_text(record)),
                    "_observed_at": stamp, "_loaded_at": loaded,
                })
                total += 1
                if len(rows) == 1024:
                    out.write_batch(pa.RecordBatch.from_pylist(rows, schema))
                    rows.clear()
            if rows:
                out.write_batch(pa.RecordBatch.from_pylist(rows, schema))
    if total != manifest["extracted_rows"]:
        raise raw.SourceError("Contagem dos Parquet difere do manifesto")
    return path, total


def apply_merge(table, source, batch):
    parquet = pq.ParquetFile(batch)
    data = pa.RecordBatchReader.from_batches(parquet.schema_arrow, parquet.iter_batches(batch_size=1024))
    match = " AND ".join(f"target.{key} = source.{key}" for key in bronze.KEYS[source])
    # Uma observação nova com o mesmo hash também avança o instante de referência.
    return (
        table.merge(data, match, source_alias="source", target_alias="target")
        .when_matched_update_all(predicate="source._observed_at > target._observed_at")
        .when_not_matched_insert_all()
        .execute()
    )


def run(manifest_key, work_dir):
    match = MANIFEST_PATH.fullmatch(manifest_key)
    if match is None:
        raise raw.SourceError("Informe a chave exata de um manifesto Raw")
    source, batch_id = match.groups()
    client, fs, options = bronze.storage_clients()
    prefix = manifest_key.removesuffix("_manifest.json")
    manifest = history.manifest_reader(client, prefix)
    uri = f"{bronze.BRONZE}/{source}"
    with tempfile.TemporaryDirectory(prefix="bronze-merge-", dir=work_dir) as folder:
        batch, count = stage_manifest(client, fs, prefix, source, batch_id, manifest, Path(folder))
        table = DeltaTable(uri, storage_options=options)
        version_before = table.version()
        metrics = apply_merge(table, source, batch) if count else {}
        inserted = metrics.get("num_target_rows_inserted", 0)
        updated = metrics.get("num_target_rows_updated", 0)
    return {
        "source": source, "batch_id": batch_id, "version_before": version_before,
        "version_after": table.version(), "source_rows": count, "inserted": inserted,
        "updated": updated, "unchanged": count - inserted - updated,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--work-dir", type=Path, required=True, help="Diretório privativo e fora do repositório")
    args = parser.parse_args()
    os.umask(0o077)
    try:
        work_dir = args.work_dir.resolve(strict=True)
        if (not work_dir.is_dir() or work_dir.is_relative_to(Path(__file__).resolve().parents[1])
                or (os.name == "posix" and work_dir.stat().st_mode & 0o077)):
            raise raw.SourceError("Diretório de trabalho deve ser privativo e fora do repositório")
        print(json.dumps(run(args.manifest, work_dir)), flush=True)
    except raw.SourceError as exc:
        parser.exit(1, f"Falha MERGE Bronze: {exc}\n")
    except Exception as exc:  # noqa: BLE001 - Relata o tipo sem expor o conteúdo das linhas.
        parser.exit(1, f"Falha MERGE Bronze: {type(exc).__name__}\n")


if __name__ == "__main__":
    main()
