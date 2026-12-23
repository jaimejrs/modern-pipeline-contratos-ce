"""Ingestão US-07: lotes imutáveis em Parquet no lake-dev via dlt.

Cada linha preserva o documento de origem em payload_json. A Bronze deve ler
somente lotes com _manifest.json confirmado.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sqlite3
import tempfile
import time
import uuid
from contextlib import closing
from datetime import UTC, date, datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API_PATH = "/transparencia/contratos/contratos"
S3_BUCKET_URL = "https://mentoria-datasets.s3.amazonaws.com"
S3_OBJECT = "unidade_gestora_202612050722.csv"
S3_SHA256 = "f93422a36ece9462672529695801796fbd89790b3383eba40a1171c4f21fd231"
PILOT_WINDOW = (date(2026, 11, 1), date(2026, 11, 30))
DEFAULT_MAX_PAGES = 40
CSV_FIELDS = (
    "id", "codigo", "titulo", "cnpj", "codigoorgao", "sigla",
    "tipoadministracao", "tipoug", "gestao", "created_at", "updated_at",
    "ano", "codigopoder", "nomepoder", "codigouf", "nomemunicipio",
)


class SourceError(RuntimeError):
    """Falha saneada da fonte ou de consistência do lote."""


class SourceUnavailable(SourceError):
    """O orçamento de retentativas da fonte foi esgotado."""


def request(url: str, *, attempts: int = 3):
    """Repete somente erros transitórios; não registra payload ou URL."""
    for attempt in range(attempts):
        try:
            return urlopen(Request(url), timeout=30)
        except HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504):
                raise SourceError(f"HTTP definitivo {exc.code}") from None
            try:
                delay = min(30, max(0, float(exc.headers.get("Retry-After", ""))))
            except ValueError:
                delay = 2**attempt
        except (URLError, TimeoutError) as exc:
            delay = 2**attempt
            if attempt == attempts - 1:
                raise SourceUnavailable(f"Falha de rede: {type(exc).__name__}") from None
        if attempt == attempts - 1:
            raise SourceUnavailable("Esgotadas tentativas para resposta transitória") from None
        time.sleep(delay)
    raise AssertionError("sem resposta após tentativas")


def window_params(window: tuple[date, date]) -> dict[str, str]:
    start, end = window
    return {
        "data_assinatura_inicio": f"{start.day:02}/{start.month:02}/{start.year:04}",
        "data_assinatura_fim": f"{end.day:02}/{end.month:02}/{end.year:04}",
    }


def api_page(base_url: str, page: int, window: tuple[date, date] | None = PILOT_WINDOW) -> dict:
    query = urlencode({"page": page, **(window_params(window) if window is not None else {})})
    with request(f"{base_url.rstrip('/')}{API_PATH}?{query}") as response:
        if "application/json" not in response.headers.get("Content-Type", "").lower():
            raise SourceError("Resposta da API não é JSON")
        try:
            payload = json.load(response)
        except (ValueError, UnicodeError):
            raise SourceError("JSON inválido na API") from None
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        raise SourceError("Envelope da API sem lista data")
    summary = payload.get("sumary")
    if not isinstance(summary, dict):
        raise SourceError("Envelope da API sem sumary")
    try:
        current = int(summary["current_page"])
        pages = int(summary["total_pages"])
        total = int(summary["total_records"])
        returned = int(summary["records_per_page"])
    except (KeyError, ValueError, TypeError):
        raise SourceError("Paginação inválida") from None
    rows = payload["data"]
    if (current != page or pages < 0 or total < 0 or returned != len(rows)
            or len(rows) > 100 or any(not isinstance(row, dict) for row in rows)):
        raise SourceError("Contadores ou registros inválidos")
    return {"rows": rows, "pages": pages, "total": total}


def signature_date(value: object) -> date | None:
    if isinstance(value, str):
        try:
            signature = date.fromisoformat(value[:10])
            return signature if signature.year > 1 else None
        except ValueError:
            pass
    return None


def api_rows(
    base_url: str, stats: dict, *, max_pages: int, window: tuple[date, date] | None = PILOT_WINDOW,
):
    first = api_page(base_url, 1, window)
    total_pages, total_records = first["pages"], first["total"]
    if total_pages > max_pages:
        raise SourceError("Consulta excede limite de páginas")
    stats.update(
        source_total_pages=total_pages, source_total_records=total_records,
        min_signature=None, max_signature=None, rows_without_valid_signature=0,
    )
    if total_records == 0:
        if first["rows"] or total_pages not in (0, 1):
            raise SourceError("Paginação incoerente para consulta vazia")
        stats["pages"] = 1
        return
    if total_pages == 0:
        raise SourceError("Paginação sem páginas para consulta com registros")

    earliest = latest = None
    with (
        tempfile.TemporaryDirectory(prefix="raw-api-") as folder,
        closing(sqlite3.connect(Path(folder) / "seen.sqlite3")) as ids,
    ):
        ids.execute("CREATE TABLE seen (id TEXT PRIMARY KEY) WITHOUT ROWID")
        for page in range(1, total_pages + 1):
            result = first if page == 1 else api_page(base_url, page, window)
            if (result["pages"], result["total"]) != (total_pages, total_records):
                raise SourceError("Totais mudaram durante a paginação")
            if not result["rows"]:
                raise SourceError("Página vazia antes do fim da consulta")
            stats["pages"] = page
            for row in result["rows"]:
                identifier = row.get("id")
                if identifier is None:
                    raise SourceError("ID ausente na API")
                try:
                    ids.execute("INSERT INTO seen (id) VALUES (?)", (str(identifier),))
                except sqlite3.IntegrityError:
                    raise SourceError("ID repetido na API") from None
                signature = signature_date(row.get("data_assinatura"))
                if signature is None:
                    stats["rows_without_valid_signature"] += 1
                else:
                    if window is not None and not window[0] <= signature <= window[1]:
                        raise SourceError("Assinatura fora da janela solicitada")
                    earliest = signature if earliest is None else min(earliest, signature)
                    latest = signature if latest is None else max(latest, signature)
                stats["rows"] += 1
                yield {"payload_json": json.dumps(row, ensure_ascii=False, separators=(",", ":"))}
            if stats["rows"] > total_records:
                raise SourceError("Total de linhas excede o informado pela API")
    if stats["rows"] != total_records:
        raise SourceError("Total de linhas difere do informado pela API")
    stats["min_signature"] = earliest.isoformat() if earliest else None
    stats["max_signature"] = latest.isoformat() if latest else None


def download_csv(path: Path, *, object_name: str, expected_sha256: str) -> dict:
    digest = hashlib.sha256()
    with request(f"{S3_BUCKET_URL}/{object_name}") as response, path.open("wb") as output:
        if "text/csv" not in response.headers.get("Content-Type", "").lower():
            raise SourceError("Objeto externo não retornou CSV")
        metadata = {
            "etag": response.headers.get("ETag"),
            "last_modified": response.headers.get("Last-Modified"),
            "content_length": response.headers.get("Content-Length"),
        }
        size = 0
        while chunk := response.read(1024 * 1024):
            digest.update(chunk)
            output.write(chunk)
            size += len(chunk)
    if metadata["content_length"] and size != int(metadata["content_length"]):
        raise SourceError("Tamanho do CSV difere do cabeçalho")
    if digest.hexdigest() != expected_sha256:
        raise SourceError("SHA-256 do CSV difere do objeto aprovado")
    return {**metadata, "size_bytes": size, "sha256": digest.hexdigest()}


def csv_rows(path: Path, stats: dict):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != CSV_FIELDS:
            raise SourceError("Cabeçalho do CSV inesperado")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise SourceError("Largura incorreta de linha CSV")
            stats["rows"] += 1
            yield {"payload_json": json.dumps(row, ensure_ascii=False, separators=(",", ":"))}


def required(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value or value == "PREENCHER_LOCALMENTE":
        raise ValueError(f"Configure {name} localmente")
    return value


def parquet_files(client, bucket: str, prefix: str) -> list[dict]:
    """Confere quantidade de linhas nos rodapés dos Parquet gravados."""
    import pyarrow.parquet as pq
    import s3fs

    fs = s3fs.S3FileSystem(
        key=required("MINIO_ACCESS_KEY"), secret=required("MINIO_SECRET_KEY"),
        client_kwargs={"endpoint_url": required("MINIO_ENDPOINT"), "region_name": "us-east-1"},
    )
    result = []
    paginator = client.get_paginator("list_objects_v2")
    for batch in paginator.paginate(Bucket=bucket, Prefix=prefix):
        for entry in batch.get("Contents", []):
            key = entry["Key"]
            if "/raw_records/" not in key or not key.endswith(".parquet"):
                continue
            with fs.open(f"{bucket}/{key}", "rb") as handle:
                parquet = pq.ParquetFile(handle)
                if "payload_json" not in parquet.schema_arrow.names:
                    raise SourceError("Parquet sem payload_json")
                rows = parquet.metadata.num_rows
            result.append({"key": key, "bytes": entry["Size"], "rows": rows})
    return sorted(result, key=lambda item: item["key"])


def dev_client():
    import boto3
    from botocore.config import Config

    bucket = required("MINIO_BUCKET_DEV")
    if os.getenv("APP_ENV", "dev") != "dev" or bucket != "lake-dev":
        raise ValueError("Piloto restrito a APP_ENV=dev e lake-dev")
    return boto3.client(
        "s3", endpoint_url=required("MINIO_ENDPOINT"),
        aws_access_key_id=required("MINIO_ACCESS_KEY"), aws_secret_access_key=required("MINIO_SECRET_KEY"),
        region_name="us-east-1", config=Config(s3={"addressing_style": "path"}),
    )


def new_prefix(source: str) -> str:
    now = datetime.now(UTC)
    return (
        f"raw/year={now:%Y}/month={now:%m}/day={now:%d}/"
        f"source={source}/batch={uuid.uuid4().hex}/"
    )


def publish_raw(source, rows, stats, origin, *, prefix=None, verify=None, pipelines_dir=None) -> dict:
    import dlt
    from dlt.destinations import filesystem
    from dlt.extract.exceptions import ResourceExtractionError
    from dlt.pipeline.exceptions import PipelineStepFailed

    with closing(rows):
        client = dev_client()
        bucket = "lake-dev"
        prefix = prefix or new_prefix(source)
        match = re.fullmatch(
            rf"raw/year=[0-9]{{4}}/month=[0-9]{{2}}/day=[0-9]{{2}}/source={source}/batch=([0-9a-f]{{32}})/",
            prefix,
        )
        if not match or source not in ("contratos", "unidades"):
            raise ValueError("Prefixo inválido para a publicação Raw")
        batch_id = match[1]
        started = datetime.now(UTC).isoformat()
        destination = filesystem(
            bucket_url=f"s3://{bucket}/{prefix}",
            credentials={
                "aws_access_key_id": required("MINIO_ACCESS_KEY"),
                "aws_secret_access_key": required("MINIO_SECRET_KEY"),
                "endpoint_url": required("MINIO_ENDPOINT"), "region_name": "us-east-1",
            },
            layout="{table_name}/{load_id}.{file_id}.{ext}",
        )
        pipeline = dlt.pipeline(
            pipeline_name=f"raw_pilot_{source}_{batch_id}", dataset_name=f"load_{batch_id}",
            destination=destination, pipelines_dir=pipelines_dir,
        )
        resource = dlt.resource(rows, name="raw_records", write_disposition="append")
        try:
            pipeline.run(resource, loader_file_format="parquet")
        except (PipelineStepFailed, ResourceExtractionError) as exc:
            cause = exc.__cause__
            while cause is not None and not isinstance(cause, SourceError):
                cause = cause.__cause__
            if isinstance(cause, SourceError):
                raise cause from None
            raise SourceError(f"Falha do dlt no lote: {type(exc).__name__}") from None
        if source == "contratos" and stats.get("source_total_records") != stats["rows"]:
            raise SourceError("Extração não consumiu o total informado pela API")
        files = parquet_files(client, bucket, prefix)
        if (sum(item["rows"] for item in files) != stats["rows"]
                or not files and (source != "contratos" or stats["source_total_records"] != 0)):
            raise SourceError("Contagem dos Parquet difere da extração")
        if source == "contratos":
            origin.update({name: value for name, value in stats.items() if name not in ("rows", "pages")})
        manifest = {
            "status": "complete", "batch_id": batch_id, "source": source,
            "started_at_utc": started, "completed_at_utc": datetime.now(UTC).isoformat(),
            "provenance": origin, "extracted_rows": stats["rows"],
            "pages": stats["pages"] if source == "contratos" else None,
            "files": files, "format": "parquet", "payload_column": "payload_json",
            "code_version": os.getenv("CODE_VERSION", "local"),
        }
        if verify is not None:
            verify(manifest)
        manifest_key = f"{prefix}_manifest.json"
        client.put_object(
            Bucket=bucket, Key=manifest_key,
            Body=json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8"),
            ContentType="application/json",
        )
        client.head_object(Bucket=bucket, Key=manifest_key)
        return {"bucket": bucket, "prefix": prefix, "batch_id": batch_id,
                "rows": stats["rows"], "pages": stats["pages"]}


def run(
    source: str,
    *,
    max_pages: int | None = None,
    window: tuple[date, date] | None = PILOT_WINDOW,
    csv_object: str = S3_OBJECT,
    csv_sha256: str = S3_SHA256,
    prefix: str | None = None,
    pipelines_dir: str | None = None,
) -> dict:
    if source == "contratos" and window is None and max_pages is None:
        raise ValueError("Informe um limite de páginas para o histórico integral")
    max_pages = DEFAULT_MAX_PAGES if max_pages is None else max_pages
    if max_pages < 1:
        raise ValueError("max_pages deve ser positivo")
    stats = {"rows": 0, "pages": 0}
    if source == "contratos":
        if window is not None and window[0] > window[1]:
            raise ValueError("A data inicial deve preceder ou coincidir com a data final")
        base = os.getenv(
            "CEARA_API_BASE_URL", "https://api-dados-abertos.cearatransparente.ce.gov.br"
        )
        origin = {"source": "api_ceara", "mode": "all_history", "max_pages": max_pages}
        if window is not None:
            bounds = window_params(window)
            origin.update(mode="signature_window", start=bounds["data_assinatura_inicio"],
                          end=bounds["data_assinatura_fim"])
        return publish_raw(
            source, api_rows(base, stats, max_pages=max_pages, window=window), stats, origin,
            prefix=prefix, pipelines_dir=pipelines_dir,
        )
    if source != "unidades":
        raise ValueError("Fonte deve ser contratos ou unidades")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.csv", csv_object):
        raise ValueError("Informe somente o nome do objeto CSV no bucket público da mentoria")
    if not re.fullmatch(r"[A-Fa-f0-9]{64}", csv_sha256):
        raise ValueError("Informe o SHA-256 esperado como 64 dígitos hexadecimais")
    dev_client()
    with tempfile.TemporaryDirectory(prefix="raw-unidades-") as folder:
        path = Path(folder) / "source.csv"
        origin = {
            "source": "s3_publico", "object": csv_object,
            **download_csv(path, object_name=csv_object, expected_sha256=csv_sha256.lower()),
        }
        return publish_raw(
            source, csv_rows(path, stats), stats, origin, prefix=prefix, pipelines_dir=pipelines_dir,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingestão Raw US-07 para lake-dev")
    parser.add_argument("source", choices=("contratos", "unidades"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--all-history", action="store_true", help="Lê todas as páginas sem filtro de assinatura")
    mode.add_argument("--start-date", type=date.fromisoformat, metavar="AAAA-MM-DD")
    parser.add_argument("--end-date", type=date.fromisoformat, metavar="AAAA-MM-DD")
    parser.add_argument("--max-pages", type=int, help="Limite de segurança por execução")
    parser.add_argument("--csv-object", help="Nome de um objeto CSV aprovado no bucket público da mentoria")
    parser.add_argument("--csv-sha256", help="SHA-256 esperado do objeto")
    args = parser.parse_args()

    window = PILOT_WINDOW
    if args.source == "contratos":
        if args.csv_object is not None or args.csv_sha256 is not None:
            parser.error("Os parâmetros do CSV são exclusivos de unidades")
        if (args.start_date is None) != (args.end_date is None):
            parser.error("Informe --start-date e --end-date juntos")
        if args.all_history:
            window = None
        if args.start_date is not None:
            window = (args.start_date, args.end_date)
    else:
        if args.all_history or args.start_date is not None or args.end_date is not None:
            parser.error("Os parâmetros de histórico e datas são exclusivos de contratos")
        if (args.csv_object is None) != (args.csv_sha256 is None):
            parser.error("Informe --csv-object e --csv-sha256 juntos")
    try:
        result = run(
            args.source, max_pages=args.max_pages, window=window,
            csv_object=args.csv_object if args.csv_object is not None else S3_OBJECT,
            csv_sha256=args.csv_sha256 if args.csv_sha256 is not None else S3_SHA256,
        )
    except (SourceError, ValueError) as exc:
        parser.exit(1, f"Falha do lote: {exc}\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()

