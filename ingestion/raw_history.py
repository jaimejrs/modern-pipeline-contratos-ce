"""Carrega o histórico Raw com inventário persistente e retomada por lote."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import tempfile
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from ingestion import raw_pilot as raw

BUCKET = "lake-dev"
DEFAULT_API = "https://api-dados-abertos.cearatransparente.ce.gov.br"
UNSIGNED = "sem-assinatura"
CSV_PART = "cadastro"

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS pages (page INTEGER PRIMARY KEY, digest TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS input_rows (
    id TEXT PRIMARY KEY, part TEXT NOT NULL, payload TEXT NOT NULL
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS input_part ON input_rows (part);
CREATE TABLE IF NOT EXISTS batches (
    part TEXT PRIMARY KEY, prefix TEXT NOT NULL, verified INTEGER NOT NULL DEFAULT 0
);
"""


def stamp() -> str:
    return datetime.now(UTC).isoformat()


def json_text(value: object) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def setting(db, name):
    row = db.execute("SELECT value FROM settings WHERE name = ?", (name,)).fetchone()
    return json.loads(row[0]) if row else None


def set_setting(db, name, value):
    db.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (name, json_text(value)))


def entry(record, *, csv=False):
    if csv:
        year, code = record.get("ano"), record.get("codigo")
        if not year or not code:
            raise raw.SourceError("Chave anual ausente no CSV")
        return "csv:" + json_text([year, code]), CSV_PART, json_text(record)
    identifier = record.get("id")
    if identifier is None or isinstance(identifier, (bool, list, dict)) or not str(identifier).strip():
        raise raw.SourceError("ID ausente ou inválido na API")
    signed = raw.signature_date(record.get("data_assinatura"))
    part = signed.isoformat()[:7] if signed else UNSIGNED
    return "api:" + str(identifier), part, json_text(record)


def page_digest(rows):
    ordered = sorted((entry(row) for row in rows), key=lambda e: e[0])
    return hashlib.sha256(json_text(ordered).encode()).hexdigest()


def capture_api(db, base, max_pages, *, fetch=raw.api_page):
    """Confirma cada página em uma transação. O inventário fechado fica congelado."""
    if setting(db, "api_completed") is not None:
        return
    first = fetch(base, 1, None)
    totals = first["pages"], first["total"]
    pages, count = totals
    if pages < 1 or count < 1 or pages > max_pages:
        raise raw.SourceError("Totais globais vazios ou fora do limite de páginas")
    expected = setting(db, "api_totals")
    last = db.execute("SELECT coalesce(max(page), 0) FROM pages").fetchone()[0]
    if expected is None:
        with db:
            set_setting(db, "api_totals", list(totals))
            set_setting(db, "api_started", stamp())

    def check_page(page, observed):
        if (observed["pages"], observed["total"]) != totals or not observed["rows"]:
            raise raw.SourceError("Totais da API mudaram ou a página veio vazia")
        old = db.execute("SELECT digest FROM pages WHERE page = ?", (page,)).fetchone()
        digest = page_digest(observed["rows"])
        if old and digest != old[0]:
            raise raw.SourceError(f"Página {page} mudou desde o inventário persistido")
        return digest

    if expected is not None and expected != list(totals):
        raise raw.SourceError("Totais da API diferem do inventário persistido")
    if last:
        check_page(1, first)
        if last > 1:
            check_page(last, fetch(base, last, None))
        print(f"RETOMADA ultima_pagina_confirmada={last}/{pages}", flush=True)
    for page in range(last + 1, pages + 1):
        data = first if page == 1 else fetch(base, page, None)
        digest = check_page(page, data)
        try:
            with db:
                db.executemany(
                    "INSERT INTO input_rows VALUES (?, ?, ?)", (entry(row) for row in data["rows"]),
                )
                db.execute("INSERT INTO pages VALUES (?, ?)", (page, digest))
        except sqlite3.IntegrityError:
            raise raw.SourceError(f"ID duplicado no inventário, página {page}") from None
        if page == 1 or page % 50 == 0 or page == pages:
            print(f"INVENTARIO paginas={page}/{pages} registros_declarados={count}", flush=True)

    check_page(1, fetch(base, 1, None))
    if pages > 1:
        check_page(pages, fetch(base, pages, None))
    observed = db.execute("SELECT count(*) FROM input_rows WHERE part != ?", (CSV_PART,)).fetchone()[0]
    if observed != count:
        raise raw.SourceError("Quantidade de IDs únicos difere do total da API")
    with db:
        set_setting(db, "api_completed", stamp())


def capture_csv(db):
    if setting(db, "csv_origin") is not None:
        return
    with tempfile.TemporaryDirectory(prefix="cadastro-", dir=setting(db, "state_path")) as folder:
        path = Path(folder) / "source.csv"
        metadata = raw.download_csv(path, object_name=raw.S3_OBJECT, expected_sha256=raw.S3_SHA256)
        stats = {"rows": 0}
        try:
            with db:
                db.executemany(
                    "INSERT INTO input_rows VALUES (?, ?, ?)",
                    (entry(json.loads(row["payload_json"]), csv=True) for row in raw.csv_rows(path, stats)),
                )
                if not stats["rows"]:
                    raise raw.SourceError("CSV vazio")
                set_setting(db, "csv_origin", {"source": "s3_publico", "object": raw.S3_OBJECT, **metadata})
        except sqlite3.IntegrityError:
            raise raw.SourceError("Chave anual duplicada no CSV aprovado") from None


def batch_prefix(db, part, source, load_manifest, reuse_csv):
    previous = db.execute("SELECT prefix, verified FROM batches WHERE part = ?", (part,)).fetchone()
    found = None
    if previous:
        found = load_manifest(previous[0])
        if found is None and previous[1]:
            raise raw.SourceError("Manifesto antes conciliado está ausente")
    elif reuse_csv and source == "unidades":
        prefix = reuse_csv.removesuffix("_manifest.json")
        found = load_manifest(prefix)
        if found is None:
            raise raw.SourceError("Manifesto do CSV para reutilização está ausente")
        previous = prefix, 0
    if found is not None:
        return previous[0], found
    prefix = raw.new_prefix(source)
    with db:
        db.execute("INSERT OR REPLACE INTO batches VALUES (?, ?, 0)", (part, prefix))
    return prefix, None


def manifest_reader(client, prefix):
    from botocore.exceptions import ClientError

    try:
        result = client.get_object(Bucket=BUCKET, Key=prefix + "_manifest.json")
    except ClientError as exc:
        if exc.response["ResponseMetadata"]["HTTPStatusCode"] == 404:
            return None
        raise
    with result["Body"] as body:
        return json.load(body)


def manifest_payloads(client, fs, prefix, manifest):
    """Lê somente os arquivos declarados e confere cada rodapé e tamanho."""
    import pyarrow.parquet as pq

    seen = set()
    for item in manifest["files"]:
        key = item["key"]
        if not key.startswith(prefix) or not key.endswith(".parquet") or key in seen:
            raise raw.SourceError("Arquivo inválido ou repetido no manifesto")
        seen.add(key)
        size = client.head_object(Bucket=BUCKET, Key=key)["ContentLength"]
        with fs.open(f"{BUCKET}/{key}", "rb") as handle:
            parquet = pq.ParquetFile(handle)
            if size != item["bytes"] or parquet.metadata.num_rows != item["rows"]:
                raise raw.SourceError("Tamanho ou rodapé diverge do manifesto")
            for batch in parquet.iter_batches(columns=["payload_json"], batch_size=1024):
                yield from batch.column(0).to_pylist()


def validate_manifest(db, part, prefix, manifest, expected):
    csv = part == CSV_PART
    origin = manifest["provenance"]
    source = "unidades" if csv else "contratos"
    if (
        manifest["status"] != "complete" or manifest["source"] != source
        or manifest["batch_id"] != prefix.rstrip("/").split("/")[-1].removeprefix("batch=")
        or manifest["extracted_rows"] != expected
        or (csv and (origin.get("object"), origin.get("sha256")) != (raw.S3_OBJECT, raw.S3_SHA256))
        or (not csv and (
            origin.get("inventory_id") != setting(db, "inventory_id") or origin.get("window") != part
        ))
    ):
        raise raw.SourceError("Identidade, origem ou contagem do manifesto divergente")


def reconcile(db, part, prefix, manifest, payloads, *, expected):
    validate_manifest(db, part, prefix, manifest, expected)
    csv = part == CSV_PART
    db.execute("CREATE TEMP TABLE IF NOT EXISTS seen_keys (id TEXT PRIMARY KEY) WITHOUT ROWID")
    mismatch = 0
    try:
        db.execute("DELETE FROM seen_keys")
        for payload in payloads:
            identifier, where, text = entry(json.loads(payload), csv=csv)
            if where != part:
                raise raw.SourceError("Registro armazenado na janela incorreta")
            db.execute("INSERT INTO seen_keys VALUES (?)", (identifier,))
            row = db.execute("SELECT payload FROM input_rows WHERE id = ? AND part = ?",
                             (identifier, part)).fetchone()
            mismatch += row is None or row[0] != text
        actual = db.execute("SELECT count(*) FROM seen_keys").fetchone()[0]
        if actual != expected or mismatch:
            raise raw.SourceError(f"Conciliação falhou: esperado={expected}, lido={actual}, divergentes={mismatch}")
    except sqlite3.IntegrityError:
        raise raw.SourceError("Chave duplicada nos Parquet do manifesto") from None
    finally:
        db.rollback()
    return actual


def publish_windows(db, client, fs, reuse_csv=None):
    groups = db.execute("SELECT part, count(*) FROM input_rows GROUP BY part ORDER BY part").fetchall()
    inventory_id = setting(db, "inventory_id")
    summary = []
    for part, expected in groups:
        csv = part == CSV_PART
        source = "unidades" if csv else "contratos"
        prefix, existing = batch_prefix(db, part, source, lambda loc: manifest_reader(client, loc), reuse_csv)

        def check(manifest, *, part=part, prefix=prefix, expected=expected):
            return reconcile(db, part, prefix, manifest, manifest_payloads(client, fs, prefix, manifest),
                             expected=expected)

        if existing is None:
            stats = {"rows": expected, "pages": None, **({"source_total_records": expected} if not csv else {})}
            origin = (
                setting(db, "csv_origin") if csv else {
                    "source": "api_ceara", "mode": "historical_window", "inventory_id": inventory_id,
                    "window": part, "capture_started_at_utc": setting(db, "api_started"),
                    "capture_completed_at_utc": setting(db, "api_completed"),
                }
            )
            rows = ({"payload_json": p[0]} for p in db.execute(
                "SELECT payload FROM input_rows WHERE part = ? ORDER BY id", (part,),
            ))
            raw.publish_raw(source, rows, stats, origin, prefix=prefix, verify=check)
            existing = manifest_reader(client, prefix)
            if existing is None:
                raise raw.SourceError("Manifesto não encontrado após a publicação")
        actual = check(existing)
        with db:
            db.execute("INSERT OR REPLACE INTO batches VALUES (?, ?, 1)", (part, prefix))
        print(f"JANELA {part} {actual} {existing['batch_id']} conciliada", flush=True)
        summary.append({"window": part, "rows": actual, "manifest": prefix + "_manifest.json"})
    return summary


def run(state: Path, max_pages: int, csv_manifest=None):
    import uuid

    import s3fs

    state = state.resolve()
    if state.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("O inventário contém dados de origem e deve ficar fora do repositório")
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.name == "posix" and state.stat().st_mode & 0o077:
        raise ValueError("Use um diretório de estado com acesso privativo")
    if csv_manifest and not (
        csv_manifest.startswith("raw/") and "/source=unidades/" in csv_manifest
        and csv_manifest.endswith("/_manifest.json")
    ):
        raise ValueError("Informe a chave do manifesto do CSV no lake-dev")
    client = raw.dev_client()
    endpoint = raw.required("MINIO_ENDPOINT")
    base = os.getenv("CEARA_API_BASE_URL", DEFAULT_API)
    config = {"endpoint": endpoint, "api": base, "csv": raw.S3_SHA256, "reuse": csv_manifest,
              "version": os.getenv("CODE_VERSION", "local")}
    with closing(sqlite3.connect(state / "lease.sqlite3", timeout=0)) as lock:
        try:
            lock.execute("BEGIN EXCLUSIVE")
        except sqlite3.OperationalError:
            raise raw.SourceError("Já existe uma execução usando este inventário") from None
        with closing(sqlite3.connect(state / "inventory.sqlite3")) as db:
            db.executescript(SCHEMA)
            existing = setting(db, "run_config")
            if existing is not None and existing != config:
                raise raw.SourceError("Configuração difere da execução persistida")
            if existing is None:
                with db:
                    set_setting(db, "run_config", config)
                    set_setting(db, "state_path", str(state))
                    set_setting(db, "inventory_id", uuid.uuid4().hex)
            report = state / "report.json"
            report.unlink(missing_ok=True)
            capture_csv(db)
            fs = s3fs.S3FileSystem(
                key=raw.required("MINIO_ACCESS_KEY"), secret=raw.required("MINIO_SECRET_KEY"),
                client_kwargs={"endpoint_url": endpoint, "region_name": "us-east-1"},
            )
            if csv_manifest:
                prefix = csv_manifest.removesuffix("_manifest.json")
                manifest = manifest_reader(client, prefix)
                if manifest is None:
                    raise raw.SourceError("Manifesto do CSV para reutilização está ausente")
                expected = db.execute("SELECT count(*) FROM input_rows WHERE part = ?", (CSV_PART,)).fetchone()[0]
                reconcile(db, CSV_PART, prefix, manifest, manifest_payloads(client, fs, prefix, manifest),
                          expected=expected)
                print(f"CADASTRO_FONTE_CONCILIADA chaves={expected}", flush=True)
            capture_api(db, base, max_pages)
            windows = publish_windows(db, client, fs, csv_manifest)
            api_rows = sum(w["rows"] for w in windows if w["window"] != CSV_PART)
            source_pages, source_rows = setting(db, "api_totals")
            if api_rows != source_rows:
                raise raw.SourceError("Soma das janelas difere do inventário de origem")
            output = {
                "inventory_id": setting(db, "inventory_id"), "source_pages": source_pages,
                "api_rows": api_rows, "csv_rows": next(w["rows"] for w in windows if w["window"] == CSV_PART),
                "capture_started_at_utc": setting(db, "api_started"),
                "capture_completed_at_utc": setting(db, "api_completed"),
                "verified_at_utc": stamp(),
                "missing_keys": 0, "extra_keys": 0, "duplicate_keys": 0, "payload_mismatches": 0,
                "windows": windows,
            }
            temp = report.with_suffix(".tmp")
            temp.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            temp.replace(report)
            print(f"CONCILIACAO api={api_rows} csv={output['csv_rows']} manifestos={len(windows)}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-dir", type=Path, required=True)
    parser.add_argument("--max-pages", type=int, required=True)
    parser.add_argument("--reuse-csv-manifest")
    args = parser.parse_args()
    if args.max_pages < 1:
        parser.error("O limite de páginas deve ser positivo")
    os.umask(0o077)
    try:
        run(args.state_dir, args.max_pages, args.reuse_csv_manifest)
    except (raw.SourceError, ValueError) as exc:
        parser.exit(1, f"Falha da carga histórica: {exc}\n")
    except Exception as exc:  # noqa: BLE001 - Boundary reports only sanitized types from third-party clients.
        parser.exit(1, f"Falha da carga histórica: {type(exc).__name__}\n")


if __name__ == "__main__":
    main()
