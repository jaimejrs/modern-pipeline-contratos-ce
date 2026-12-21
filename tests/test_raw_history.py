import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock, patch

from ingestion import raw_history as history
from ingestion import raw_pilot as raw


def setup(db):
    db.executescript(history.SCHEMA)
    with db:
        history.set_setting(db, "inventory_id", "inventario-teste")


def page(number, *, pages=4, value=None):
    return {
        "pages": pages, "total": pages,
        "rows": [{"id": number, "data_assinatura": value}],
    }


def pilot_manifest(prefix, *, count=1):
    return {
        "status": "complete", "source": "contratos", "batch_id": prefix.rstrip("/").split("=")[-1],
        "extracted_rows": count, "files": [],
        "provenance": {"inventory_id": "inventario-teste", "window": "2024-06"},
    }


class HistoryTests(unittest.TestCase):
    def test_resume_reopens_persisted_database_and_skips_middle_page(self):
        calls = []

        def failing(_base, number, _window):
            if number == 4:
                raise raw.SourceError("interrupção de teste")
            return page(number)

        def resumed(_base, number, _window):
            calls.append(number)
            return page(number)

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "inventory.sqlite3"
            with closing(sqlite3.connect(path)) as db:
                setup(db)
                with self.assertRaisesRegex(raw.SourceError, "interrupção"):
                    history.capture_api(db, "https://example.test", 10, fetch=failing)
            with closing(sqlite3.connect(path)) as db:
                history.capture_api(db, "https://example.test", 10, fetch=resumed)
                self.assertEqual(calls, [1, 3, 4, 1, 4])
                self.assertEqual(db.execute("SELECT count(*) FROM input_rows").fetchone(), (4,))
                self.assertEqual(db.execute("SELECT DISTINCT part FROM input_rows").fetchall(),
                                 [(history.UNSIGNED,)])
                history.capture_api(db, "https://example.test", 10, fetch=resumed)
                self.assertEqual(calls, [1, 3, 4, 1, 4])

    def test_resume_fails_closed_when_a_checkpoint_anchor_changes(self):
        def failing(_base, number, _window):
            if number == 3:
                raise raw.SourceError("interrupção")
            return page(number)

        def changed(_base, number, _window):
            return page(number, value="2024-06-03" if number == 2 else None)

        with closing(sqlite3.connect(":memory:")) as db:
            setup(db)
            with self.assertRaises(raw.SourceError):
                history.capture_api(db, "https://example.test", 10, fetch=failing)
            with self.assertRaisesRegex(raw.SourceError, "Página 2 mudou"):
                history.capture_api(db, "https://example.test", 10, fetch=changed)
            self.assertIsNone(history.setting(db, "api_completed"))

    def test_inventory_rejects_repeated_id_across_pages(self):
        def repeated(_base, _number, _window):
            return page(1, pages=2)

        with closing(sqlite3.connect(":memory:")) as db:
            setup(db)
            with self.assertRaisesRegex(raw.SourceError, "ID duplicado"):
                history.capture_api(db, "https://example.test", 10, fetch=repeated)
            self.assertEqual(db.execute("SELECT count(*) FROM pages").fetchone(), (1,))

    def test_reconciliation_checks_content_and_key_not_only_count(self):
        contract = {"id": 24, "data_assinatura": "2024-06-01", "cod_orgao": "00000001"}
        prefix = raw.new_prefix("contratos")
        manifest = pilot_manifest(prefix)
        with closing(sqlite3.connect(":memory:")) as db:
            setup(db)
            with db:
                db.execute("INSERT INTO input_rows VALUES (?, ?, ?)", history.entry(contract))
            self.assertEqual(history.reconcile(
                db, "2024-06", prefix, manifest, [json.dumps(contract)], expected=1,
            ), 1)
            for changed in ({**contract, "id": 25}, {**contract, "cod_orgao": "00000002"}):
                with self.assertRaisesRegex(raw.SourceError, "divergentes=1"):
                    history.reconcile(db, "2024-06", prefix, manifest, [json.dumps(changed)], expected=1)
            with self.assertRaisesRegex(raw.SourceError, "Chave duplicada"):
                history.reconcile(db, "2024-06", prefix, manifest, [json.dumps(contract)] * 2, expected=1)

    def test_crash_after_manifest_does_not_publish_again(self):
        contract = {"id": 24, "data_assinatura": "2024-06-01"}
        published = {}

        def interrupted(_source, rows, _stats, _origin, *, prefix, verify):
            self.assertEqual(len(list(rows)), 1)
            manifest = pilot_manifest(prefix)
            verify(manifest)
            published[prefix] = manifest
            raise raw.SourceError("interrupção após gravar manifesto")

        with closing(sqlite3.connect(":memory:")) as db:
            setup(db)
            with db:
                db.execute("INSERT INTO input_rows VALUES (?, ?, ?)", history.entry(contract))
            with (
                patch.object(history, "manifest_reader", side_effect=lambda _, p: published.get(p)),
                patch.object(history, "manifest_payloads", return_value=[json.dumps(contract)]),
                patch.object(raw, "publish_raw", side_effect=interrupted) as publish,
            ):
                with self.assertRaisesRegex(raw.SourceError, "interrupção"):
                    history.publish_windows(db, None, None)
                result = history.publish_windows(db, None, None)
                self.assertEqual(publish.call_count, 1)
            self.assertEqual(result[0]["rows"], 1)
            self.assertTrue(result[0]["manifest"].startswith(next(iter(published))))

    def test_reconciles_parquet_from_manifest_and_rejects_wrong_size(self):
        import pyarrow as pa
        import pyarrow.parquet as pq

        contract = {"id": 24, "data_assinatura": "2024-06-01", "cod_orgao": "00000001"}
        prefix = raw.new_prefix("contratos")
        manifest = pilot_manifest(prefix)
        with tempfile.TemporaryDirectory() as folder, closing(sqlite3.connect(":memory:")) as db:
            path = Path(folder) / "upload.parquet"
            pq.write_table(pa.table({"payload_json": [json.dumps(contract)]}), path)
            size = path.stat().st_size
            manifest["files"] = [{"key": prefix + path.name, "rows": 1, "bytes": size}]
            client = Mock()
            client.head_object.return_value = {"ContentLength": size}
            fs = Mock()
            fs.open.side_effect = lambda _key, mode: path.open(mode)
            setup(db)
            with db:
                db.execute("INSERT INTO input_rows VALUES (?, ?, ?)", history.entry(contract))

            def audit():
                return history.reconcile(
                    db, "2024-06", prefix, manifest,
                    history.manifest_payloads(client, fs, prefix, manifest), expected=1,
                )

            self.assertEqual(audit(), 1)
            client.head_object.return_value = {"ContentLength": size + 1}
            with self.assertRaisesRegex(raw.SourceError, "Tamanho ou rodapé"):
                audit()

    def test_unpublished_prefix_is_replaced_but_verified_manifest_cannot_disappear(self):
        with closing(sqlite3.connect(":memory:")) as db:
            setup(db)
            old, _ = history.batch_prefix(db, "2024-06", "contratos", lambda _: None, None)
            new, _ = history.batch_prefix(db, "2024-06", "contratos", lambda _: None, None)
            self.assertNotEqual(old, new)
            with db:
                db.execute("UPDATE batches SET verified = 1")
            with self.assertRaisesRegex(raw.SourceError, "antes conciliado"):
                history.batch_prefix(db, "2024-06", "contratos", lambda _: None, None)


if __name__ == "__main__":
    unittest.main()
