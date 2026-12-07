"""Piloto US-07: lotes imutáveis em Parquet no lake-dev via dlt.

Cada linha preserva o documento de origem em payload_json. A Bronze deve ler
somente lotes com _manifest.json confirmado.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API_PATH = "/transparencia/contratos/contratos"
S3_URL = "https://mentoria-datasets.s3.amazonaws.com/unidade_gestora_202612050722.csv"
S3_SHA256 = "f93422a36ece9462672529695801796fbd89790b3383eba40a1171c4f21fd231"
CSV_FIELDS = (
    "id", "codigo", "titulo", "cnpj", "codigoorgao", "sigla",
    "tipoadministracao", "tipoug", "gestao", "created_at", "updated_at",
    "ano", "codigopoder", "nomepoder", "codigouf", "nomemunicipio",
)


class SourceError(RuntimeError):
    """Falha saneada da fonte ou de consistência do lote."""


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
                raise SourceError(f"Falha de rede: {type(exc).__name__}") from None
        if attempt == attempts - 1:
            raise SourceError("Esgotadas tentativas para resposta transitória") from None
        time.sleep(delay)
    raise AssertionError("sem resposta após tentativas")


def api_page(base_url: str, page: int) -> dict:
    query = urlencode({
        "data_assinatura_inicio": "01/11/2026",
        "data_assinatura_fim": "30/11/2026",
        "page": page,
    })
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


def api_rows(base_url: str, stats: dict, *, max_pages: int):
    expected = None
    ids: set[str] = set()
    for page in range(1, max_pages + 1):
        result = api_page(base_url, page)
        totals = result["pages"], result["total"]
        if expected is None:
            expected = totals
            if expected[0] > max_pages:
                raise SourceError("Janela excede limite de páginas")
        elif totals != expected:
            raise SourceError("Totais mudaram durante a paginação")
        if (page <= expected[0] and not result["rows"]
                or page > expected[0] and result["rows"]):
            raise SourceError("Página vazia ou excedente inesperada")
        stats["pages"] = page
        for row in result["rows"]:
            identifier = row.get("id")
            if identifier is None or str(identifier) in ids:
                raise SourceError("ID ausente ou repetido entre páginas")
            ids.add(str(identifier))
            stats["rows"] += 1
            yield {"payload_json": json.dumps(row, ensure_ascii=False, separators=(",", ":"))}
        if page >= expected[0]:
            break
    if stats["rows"] != expected[1]:
        raise SourceError("Total de linhas difere do informado pela API")


def download_csv(path: Path) -> dict:
    digest = hashlib.sha256()
    with request(S3_URL) as response, path.open("wb") as output:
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
    if digest.hexdigest() != S3_SHA256:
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


def run(source: str, *, max_pages: int = 40) -> dict:
    import boto3
    import dlt
    from botocore.config import Config
    from dlt.destinations import filesystem

    if os.getenv("APP_ENV", "dev") != "dev" or required("MINIO_BUCKET_DEV") != "lake-dev":
        raise ValueError("Piloto restrito a APP_ENV=dev e lake-dev")
    if max_pages < 1 or max_pages > 40:
        raise ValueError("max_pages deve estar entre 1 e 40")
    endpoint = required("MINIO_ENDPOINT")
    key, secret = required("MINIO_ACCESS_KEY"), required("MINIO_SECRET_KEY")
    client = boto3.client(
        "s3", endpoint_url=endpoint, aws_access_key_id=key, aws_secret_access_key=secret,
        region_name="us-east-1", config=Config(s3={"addressing_style": "path"}),
    )
    batch_id = uuid.uuid4().hex
    now = datetime.now(timezone.utc)
    prefix = (
        f"raw/year={now:%Y}/month={now:%m}/day={now:%d}/"
        f"source={source}/batch={batch_id}/"
    )
    stats = {"rows": 0, "pages": 0}
    started = now.isoformat()
    temp_path = None
    try:
        if source == "contratos":
            base = os.getenv(
                "CEARA_API_BASE_URL", "https://api-dados-abertos.cearatransparente.ce.gov.br"
            )
            rows = api_rows(base, stats, max_pages=max_pages)
            origin = {"source": "api_ceara", "start": "01/11/2026", "end": "30/11/2026"}
        elif source == "unidades":
            with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tmp:
                temp_path = Path(tmp.name)
            origin = {
                "source": "s3_publico", "object": "unidade_gestora_202612050722.csv",
                **download_csv(temp_path),
            }
            rows = csv_rows(temp_path, stats)
        else:
            raise ValueError("Fonte deve ser contratos ou unidades")
        destination = filesystem(
            bucket_url=f"s3://{bucket}/{prefix}",
            credentials={
                "aws_access_key_id": key, "aws_secret_access_key": secret,
                "endpoint_url": endpoint, "region_name": "us-east-1",
            },
            layout="{table_name}/{load_id}.{file_id}.{ext}",
        )
        pipeline = dlt.pipeline(
            pipeline_name=f"raw_pilot_{source}_{batch_id}", dataset_name=f"load_{batch_id}",
            destination=destination,
        )
        resource = dlt.resource(rows, name="raw_records", write_disposition="append")
        pipeline.run(resource, loader_file_format="parquet")
        files = parquet_files(client, bucket, prefix)
        if not files or sum(item["rows"] for item in files) != stats["rows"]:
            raise SourceError("Contagem dos Parquet difere da extração")
        manifest = {
            "status": "complete", "batch_id": batch_id, "source": source,
            "started_at_utc": started, "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            "provenance": origin, "extracted_rows": stats["rows"],
            "pages": stats["pages"] if source == "contratos" else None,
            "files": files, "format": "parquet", "payload_column": "payload_json",
            "code_version": os.getenv("CODE_VERSION", "local"),
        }
        manifest_key = f"{prefix}_manifest.json"
        client.put_object(
            Bucket=bucket, Key=manifest_key,
            Body=json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8"),
            ContentType="application/json",
        )
        client.head_object(Bucket=bucket, Key=manifest_key)
        return {"bucket": bucket, "prefix": prefix, "batch_id": batch_id,
                "rows": stats["rows"], "pages": stats["pages"]}
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Piloto US-07 para lake-dev")
    parser.add_argument("source", choices=("contratos", "unidades"))
    parser.add_argument("--max-pages", type=int, default=40)
    args = parser.parse_args()
    try:
        result = run(args.source, max_pages=args.max_pages)
    except (SourceError, ValueError) as exc:
        parser.exit(1, f"Falha do lote: {exc}\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()

