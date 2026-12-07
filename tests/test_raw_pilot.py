"""Testes do contrato das fontes e da fidelidade do payload no dlt."""

from __future__ import annotations

import csv
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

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
        self.assertEqual(stats, {"rows": 2, "pages": 2})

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

