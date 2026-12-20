"""Testes do contrato das fontes e da fidelidade do payload no dlt."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

from ingestion import raw_pilot as raw


class Response(io.BytesIO):
    def __init__(self, content: bytes, media_type: str = "application/json"):
        super().__init__(content)
        self.headers = {"Content-Type": media_type}


def page(number: int, pages: int, total: int, rows: list[dict]) -> Response:
    content = {
        "data": rows,
        "sumary": {
            "current_page": str(number),
            "total_pages": pages,
            "total_records": total,
            "records_per_page": len(rows),
        },
    }
    return Response(json.dumps(content).encode())


class RawPilotTests(unittest.TestCase):
    def test_two_pages_keep_original_rows_and_zeros(self):
        stats = {"rows": 0, "pages": 0}
        responses = [
            page(1, 2, 2, [{"id": 1, "cod_gestora": "001234"}]),
            page(2, 2, 2, [{"id": 2, "cod_gestora": "000001"}]),
        ]
        with patch.object(raw, "request", side_effect=responses):
            result = list(raw.api_rows("https://example.test", stats, max_pages=2))
        self.assertEqual([json.loads(row["payload_json"])["cod_gestora"] for row in result],
                         ["001234", "000001"])
        self.assertEqual((stats["rows"], stats["pages"]), (2, 2))

    def test_http_200_text_does_not_create_a_batch(self):
        with (
            patch.object(raw, "request", return_value=Response(b"erro", "text/plain")),
            self.assertRaisesRegex(raw.SourceError, "não é JSON"),
        ):
            raw.api_page("https://example.test", 1)

    def test_changed_total_and_duplicate_abort_window(self):
        cases = [
            [page(1, 2, 2, [{"id": 1}]), page(2, 2, 3, [{"id": 2}])],
            [page(1, 2, 2, [{"id": 1}]), page(2, 2, 2, [{"id": 1}])],
        ]
        for responses in cases:
            with (
                self.subTest(responses=responses),
                patch.object(raw, "request", side_effect=responses),
                self.assertRaises(raw.SourceError),
            ):
                list(raw.api_rows("https://example.test",
                                  {"rows": 0, "pages": 0}, max_pages=2))

    def test_page_limit_stops_before_second_request(self):
        with patch.object(raw, "request", return_value=page(1, 28, 2713, [{"id": 1}])) as mocked:
            with self.assertRaisesRegex(raw.SourceError, "limite"):
                list(raw.api_rows("https://example.test", {"rows": 0, "pages": 0},
                                  max_pages=2))
            self.assertEqual(mocked.call_count, 1)

    def test_signature_window_controls_request_and_keeps_borders(self):
        window = (date(2024, 2, 29), date(2024, 3, 1))
        stats = {"rows": 0, "pages": 0}
        rows = [
            {"id": 1, "data_assinatura": "2024-02-29"},
            {"id": 2, "data_assinatura": "2024-03-01"},
        ]
        with patch.object(raw, "request", return_value=page(1, 1, 2, rows)) as requested:
            result = list(raw.api_rows("https://example.test", stats, max_pages=1, window=window))
        self.assertEqual(len(result), 2)
        self.assertEqual(parse_qs(urlsplit(requested.call_args.args[0]).query), {
            "page": ["1"], "data_assinatura_inicio": ["29/02/2024"], "data_assinatura_fim": ["01/03/2024"],
        })
        self.assertEqual((stats["min_signature"], stats["max_signature"]), ("2024-02-29", "2024-03-01"))

    def test_all_history_accepts_more_than_40_pages_and_preserves_absent_signatures(self):
        stats = {"rows": 0, "pages": 0}
        responses = (
            page(i, 53, 53, [{"id": i, "data_assinatura": None if i == 1 else "1999-01-01"}])
            for i in range(1, 54)
        )
        with patch.object(raw, "request", side_effect=responses) as requested:
            result = list(raw.api_rows("https://example.test", stats, max_pages=53, window=None))
        self.assertEqual(len(result), 53)
        self.assertIsNone(json.loads(result[0]["payload_json"])["data_assinatura"])
        self.assertEqual(parse_qs(urlsplit(requested.call_args.args[0]).query), {"page": ["53"]})
        self.assertEqual(stats, {
            "rows": 53, "pages": 53, "source_total_pages": 53, "source_total_records": 53,
            "rows_without_valid_signature": 1, "min_signature": "1999-01-01", "max_signature": "1999-01-01",
        })

    def test_csv_download_checks_configured_object_and_hash(self):
        contents = b"codigo\n001234\n"
        digest = hashlib.sha256(contents).hexdigest()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "source.csv"
            with patch.object(raw, "request", return_value=Response(contents, "text/csv")) as requested:
                result = raw.download_csv(path, object_name="unidades_aprovadas.csv", expected_sha256=digest)
            requested.assert_called_once_with(f"{raw.S3_BUCKET_URL}/unidades_aprovadas.csv")
            self.assertEqual(result["sha256"], digest)
            self.assertEqual(result["size_bytes"], len(contents))
            with (
                patch.object(raw, "request", return_value=Response(contents, "text/csv")),
                self.assertRaisesRegex(raw.SourceError, "SHA-256"),
            ):
                raw.download_csv(path, object_name="unidades_aprovadas.csv", expected_sha256="0" * 64)

    def test_cli_requires_pairs_and_explicit_limit_for_all_history(self):
        cases = [
            ["contratos", "--start-date", "2024-02-29"],
            ["contratos", "--all-history"],
            ["unidades", "--csv-object", "unidades_aprovadas.csv"],
        ]
        for case in cases:
            with (
                self.subTest(args=case),
                patch("sys.argv", ["raw_pilot", *case]),
                patch("sys.stderr", new_callable=io.StringIO),
                self.assertRaises(SystemExit),
            ):
                raw.main()

    def test_run_publishes_manifest_for_confirmed_empty_window(self):
        access = {
            "MINIO_BUCKET_DEV": "lake-dev", "MINIO_ENDPOINT": "http://example.test:9000",
            "MINIO_ACCESS_KEY": "synthetic", "MINIO_SECRET_KEY": "synthetic",
        }
        fake_pipeline = Mock()
        fake_pipeline.run.side_effect = lambda resource, **_: list(resource)
        with (
            patch.dict(raw.os.environ, access, clear=True),
            patch("boto3.client") as client,
            patch("dlt.destinations.filesystem"),
            patch("dlt.pipeline", return_value=fake_pipeline),
            patch.object(raw, "parquet_files", return_value=[]),
            patch.object(raw, "request", return_value=page(1, 0, 0, [])),
        ):
            raw.run("contratos", window=(date(2024, 2, 1), date(2024, 2, 29)))
        manifest = json.loads(client.return_value.put_object.call_args.kwargs["Body"])
        self.assertEqual(manifest["status"], "complete")
        self.assertEqual(manifest["files"], [])
        self.assertEqual(manifest["extracted_rows"], 0)
        self.assertEqual(manifest["pages"], 1)
        self.assertEqual(manifest["provenance"]["source_total_pages"], 0)

    def test_incomplete_api_batch_never_publishes_manifest(self):
        access = {
            "MINIO_BUCKET_DEV": "lake-dev", "MINIO_ENDPOINT": "http://example.test:9000",
            "MINIO_ACCESS_KEY": "synthetic", "MINIO_SECRET_KEY": "synthetic",
        }
        fake_pipeline = Mock()
        fake_pipeline.run.side_effect = lambda resource, **_: list(resource)
        responses = [page(1, 2, 3, [{"id": 1}]), page(2, 2, 3, [{"id": 2}])]
        with (
            patch.dict(raw.os.environ, access, clear=True),
            patch("boto3.client") as client,
            patch("dlt.destinations.filesystem"),
            patch("dlt.pipeline", return_value=fake_pipeline),
            patch.object(raw, "request", side_effect=responses),
            self.assertRaisesRegex(raw.SourceError, "Total de linhas difere"),
        ):
            raw.run("contratos", max_pages=2, window=None)
        client.return_value.put_object.assert_not_called()

    def test_429_retry_after(self):
        error = HTTPError("https://example.test", 429, "limit", {"Retry-After": "0"}, None)
        with (
            patch.object(raw, "urlopen", side_effect=[error, Response(b"ok")]) as opened,
            patch.object(raw.time, "sleep") as sleep,
        ):
            self.assertEqual(raw.request("https://example.test").read(), b"ok")
        self.assertEqual(opened.call_count, 2)
        sleep.assert_called_once_with(0.0)

    def test_csv_as_text_and_wrong_width(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "source.csv"
            with path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=raw.CSV_FIELDS)
                writer.writeheader()
                writer.writerow({key: "001234" if key == "codigo" else "x"
                                 for key in raw.CSV_FIELDS})
            stats = {"rows": 0}
            payload = list(raw.csv_rows(path, stats))
            self.assertEqual(json.loads(payload[0]["payload_json"])["codigo"], "001234")
            self.assertEqual(stats["rows"], 1)
            with path.open("a", encoding="utf-8") as handle:
                handle.write("coluna,extra\n")
            with self.assertRaises(raw.SourceError):
                list(raw.csv_rows(path, {"rows": 0}))

    def test_dlt_parquet_roundtrip_preserves_document(self):
        import dlt
        import pyarrow.parquet as pq
        from dlt.destinations import filesystem

        with tempfile.TemporaryDirectory() as folder:
            pipeline = dlt.pipeline(
                pipeline_name="test_raw_roundtrip",
                dataset_name="pilot",
                destination=filesystem(bucket_url=Path(folder).as_uri()),
                pipelines_dir=folder,
            )
            original = {"id": 1, "cod_gestora": "001234", "nested": {"value": None}}
            data = [{"payload_json": json.dumps(original, ensure_ascii=False)}]
            pipeline.run(dlt.resource(data, name="raw_records"), loader_file_format="parquet")
            paths = list(Path(folder).rglob("*.parquet"))
            self.assertTrue(paths)
            payloads = []
            for path in paths:
                if "raw_records" in path.parts:
                    payloads.extend(pq.read_table(path)["payload_json"].to_pylist())
            self.assertEqual([json.loads(value) for value in payloads], [original])


if __name__ == "__main__":
    unittest.main()

