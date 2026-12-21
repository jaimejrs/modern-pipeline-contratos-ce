import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock, patch

import pyarrow as pa
import pyarrow.parquet as pq

from ingestion import bronze_bootstrap as bronze
from ingestion import raw_history as history
from ingestion import raw_pilot as raw


class BronzeBootstrapTests(unittest.TestCase):
    def test_csv_delta_reuses_version_zero_and_preserves_text_keys(self):
        with tempfile.TemporaryDirectory() as folder, closing(sqlite3.connect(":memory:")) as db:
            db.executescript(history.SCHEMA)
            root = Path(folder)
            sample = {"ano": "2026", "codigo": "001234"}
            payload = history.json_text(sample)
            db.execute("INSERT INTO input_rows VALUES (?, ?, ?)", history.entry(sample, csv=True))
            prefix = raw.new_prefix("unidades")
            key = prefix + "data.parquet"
            path = root / "raw.parquet"
            pq.write_table(pa.table({"payload_json": [payload]}), path)
            client = Mock()
            client.head_object.return_value = {"ContentLength": path.stat().st_size}
            fs = Mock()
            fs.open.side_effect = lambda _key, mode: path.open(mode)
            stamp = "2026-12-20T18:00:00+00:00"
            manifest = {
                "status": "complete", "source": "unidades", "batch_id": prefix.rstrip("/").split("=")[-1],
                "extracted_rows": 1, "completed_at_utc": stamp,
                "provenance": {"object": raw.S3_OBJECT, "sha256": raw.S3_SHA256},
                "files": [{"key": key, "bytes": path.stat().st_size, "rows": 1}],
            }
            report = {"inventory_id": "test", "csv_rows": 1,
                      "windows": [{"window": "cadastro", "rows": 1, "manifest": prefix + "_manifest.json"}]}
            staged = root / "staged.parquet"
            target = str(root / "delta")
            with patch.object(history, "manifest_reader", return_value=manifest):
                for _ in range(2):
                    count, _ = bronze.prepare(db, client, fs, report, "unidades", staged,
                                              bronze.datetime.fromisoformat(stamp))
                    result = bronze.publish_and_check(db, "unidades", staged, target, {}, "test", count)
                    self.assertEqual((result["version"], result["rows"]), (0, 1))
            actual = bronze.DeltaTable(target).to_pyarrow_table().to_pylist()[0]
            self.assertEqual((actual["ano"], actual["codigo"]), ("2026", "001234"))
