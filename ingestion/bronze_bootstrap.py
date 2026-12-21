"""Inicializa a Bronze com o inventário conciliado do SCRUM-119."""

import argparse
import hashlib
import json
import os
import sqlite3
import tempfile
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import s3fs
from deltalake import DeltaTable, write_deltalake
from deltalake.exceptions import TableNotFoundError

from ingestion import raw_history as history
from ingestion import raw_pilot as raw

BRONZE = "s3://lake-dev/bronze"
KEYS = {"contratos": ("id",), "unidades": ("ano", "codigo")}
UTC_TIMESTAMP = pa.timestamp("us", tz="UTC")


def schema(source):
    keys = [(key, pa.int64() if key == "id" else pa.string()) for key in KEYS[source]]
    return pa.schema(keys + [
        ("payload_json", pa.string()), ("_inventory_id", pa.string()),
        ("_source_file", pa.string()), ("_batch_id", pa.string()), ("_record_hash", pa.string()),
        ("_observed_at", UTC_TIMESTAMP), ("_loaded_at", UTC_TIMESTAMP),
    ])


def key_values(source, record):
    values = tuple(record.get(name) for name in KEYS[source])
    if source == "contratos":
        if type(values[0]) is not int:
            raise raw.SourceError("ID de contrato inválido para a Bronze")
    elif any(not isinstance(value, str) or not value.strip() for value in values):
        raise raw.SourceError("Chave anual inválida para a Bronze")
    return values


def payload_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def observed_at(manifest):
    stamp = datetime.fromisoformat(
        manifest["provenance"].get("capture_completed_at_utc", manifest["completed_at_utc"]),
    )
    if stamp.tzinfo is None:
        raise raw.SourceError("Instante de observação do manifesto sem fuso")
    return stamp.astimezone(UTC)


def prepare(db, client, fs, report, source, path, loaded):
    csv = source == "unidades"
    db.execute("DROP TABLE IF EXISTS temp.expected")
    db.execute("CREATE TEMP TABLE expected (id TEXT PRIMARY KEY, lineage TEXT NOT NULL) WITHOUT ROWID")
    items = [w for w in report["windows"] if (w["window"] == history.CSV_PART) == csv]
    seen_files = set()
    with pq.ParquetWriter(path, schema(source), compression="zstd") as writer:
        for window in items:
            part, key, expected = window["window"], window["manifest"], window["rows"]
            prefix = key.removesuffix("_manifest.json")
            if not key.startswith("raw/") or f"/source={source}/batch=" not in key or prefix == key:
                raise raw.SourceError("Caminho de manifesto inválido")
            manifest = history.manifest_reader(client, prefix)
            if manifest is None:
                raise raw.SourceError("Manifesto conciliado ausente")
            files = manifest["files"]
            history.validate_manifest(db, part, prefix, manifest, expected)
            observed = observed_at(manifest)
            actual = 0
            for item in files:
                if item["key"] in seen_files:
                    raise raw.SourceError("Arquivo repetido no relatório")
                seen_files.add(item["key"])
                rows = []
                for payload in history.manifest_payloads(client, fs, prefix, {"files": [item]}):
                    record = json.loads(payload)
                    values = key_values(source, record)
                    identifier, record_part, canonical = history.entry(record, csv=csv)
                    inventory = db.execute(
                        "SELECT payload FROM input_rows WHERE id = ? AND part = ?", (identifier, part),
                    ).fetchone()
                    if record_part != part or inventory != (canonical,):
                        raise raw.SourceError("Chave, janela ou conteúdo Raw diverge do inventário")
                    digest = payload_hash(canonical)
                    lineage = [item["key"], manifest["batch_id"], digest, observed.isoformat()]
                    try:
                        db.execute("INSERT INTO expected VALUES (?, ?)", (identifier, history.json_text(lineage)))
                    except sqlite3.IntegrityError:
                        raise raw.SourceError("Chave repetida entre arquivos ou janelas") from None
                    rows.append({
                        **dict(zip(KEYS[source], values, strict=True)), "payload_json": payload,
                        "_inventory_id": report["inventory_id"], "_source_file": lineage[0],
                        "_batch_id": lineage[1], "_record_hash": digest,
                        "_observed_at": observed, "_loaded_at": loaded,
                    })
                    actual += 1
                    if len(rows) == 1024:
                        writer.write_batch(pa.RecordBatch.from_pylist(rows, schema(source)))
                        rows.clear()
                if rows:
                    writer.write_batch(pa.RecordBatch.from_pylist(rows, schema(source)))
            if actual != expected:
                raise raw.SourceError("Contagem Raw por janela difere do relatório")
            db.commit()
    count = db.execute("SELECT count(*) FROM expected").fetchone()[0]
    if count != report["csv_rows" if csv else "api_rows"] or not count:
        raise raw.SourceError("Total da preparação difere do inventário")
    return count, len(items)


def publish_and_check(db, source, path, uri, options, inventory, count):
    try:
        table = DeltaTable(uri, storage_options=options)
        if table.version() != 0:
            raise raw.SourceError("A tabela Delta já recebeu alterações após a inicialização")
    except TableNotFoundError:
        parquet = pq.ParquetFile(path)
        data = pa.RecordBatchReader.from_batches(parquet.schema_arrow, parquet.iter_batches(batch_size=1024))
        write_deltalake(uri, data, mode="error", storage_options=options)
        table = DeltaTable(uri, storage_options=options)
    for batch in table.to_pyarrow_dataset().scanner(batch_size=1024, use_threads=False).to_batches():
        for row in batch.to_pylist():
            record = json.loads(row["payload_json"])
            identifier, _, canonical = history.entry(record, csv=source == "unidades")
            digest = payload_hash(canonical)
            lineage = history.json_text([row["_source_file"], row["_batch_id"], digest,
                                         row["_observed_at"].isoformat()])
            if (row["_inventory_id"] != inventory or row["_loaded_at"] is None
                    or row["_record_hash"] != digest
                    or tuple(row[k] for k in KEYS[source]) != key_values(source, record)
                    or db.execute("DELETE FROM expected WHERE id = ? AND lineage = ?",
                                  (identifier, lineage)).rowcount != 1):
                raise raw.SourceError("Chave, conteúdo ou linhagem divergente na Delta")
    if db.execute("SELECT 1 FROM expected LIMIT 1").fetchone():
        raise raw.SourceError("Chaves ausentes na Delta")
    db.commit()
    return {"uri": uri, "version": table.version(), "rows": count}


def storage_clients():
    client = raw.dev_client()
    endpoint = raw.required("MINIO_ENDPOINT")
    access, secret = raw.required("MINIO_ACCESS_KEY"), raw.required("MINIO_SECRET_KEY")
    fs = s3fs.S3FileSystem(key=access, secret=secret,
                         client_kwargs={"endpoint_url": endpoint, "region_name": "us-east-1"})
    options = {
        "AWS_ENDPOINT_URL": endpoint, "AWS_ACCESS_KEY_ID": access, "AWS_SECRET_ACCESS_KEY": secret,
        "AWS_REGION": "us-east-1", "AWS_CONDITIONAL_PUT": "etag",
        "AWS_ALLOW_HTTP": str(endpoint.startswith("http://")).lower(),
    }
    return client, fs, options


def run(state):
    client, fs, options = storage_clients()
    if os.name == "posix" and state.stat().st_mode & 0o077:
        raise raw.SourceError("Diretório de inventário deve ser privativo")
    report = json.loads((state / "report.json").read_text(encoding="utf-8"))
    with closing(sqlite3.connect((state / "inventory.sqlite3").as_uri() + "?mode=ro", uri=True)) as db:
        verified = dict(db.execute("SELECT part, prefix || '_manifest.json' FROM batches WHERE verified = 1"))
        reported = {row["window"]: row["manifest"] for row in report["windows"]}
        if (history.setting(db, "inventory_id") != report["inventory_id"]
                or history.setting(db, "api_completed") != report["capture_completed_at_utc"]
                or verified != reported or len(reported) != len(report["windows"])
                or any(report[k] != 0 for k in ("missing_keys", "extra_keys", "duplicate_keys", "payload_mismatches"))):
            raise raw.SourceError("Relatório Raw não corresponde ao inventário conciliado")
        loaded = datetime.now(UTC)
        for source in KEYS:
            with tempfile.TemporaryDirectory(prefix="bronze-", dir=state) as staging:
                path = Path(staging) / "bootstrap.parquet"
                count, manifests = prepare(db, client, fs, report, source, path, loaded)
                result = publish_and_check(db, source, path, f"{BRONZE}/{source}", options,
                                           report["inventory_id"], count)
                print(json.dumps({"source": source, "manifests": manifests, **result}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-dir", type=Path, required=True)
    options = parser.parse_args()
    os.umask(0o077)
    try:
        run(options.state_dir.resolve())
    except raw.SourceError as exc:
        parser.exit(1, f"Falha Bronze: {exc}\n")
    except Exception as exc:  # noqa: BLE001 - Report only sanitized types from storage and Arrow.
        parser.exit(1, f"Falha Bronze: {type(exc).__name__}\n")


if __name__ == "__main__":
    main()
