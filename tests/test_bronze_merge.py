import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import pyarrow as pa
import pyarrow.parquet as pq
from deltalake import DeltaTable, write_deltalake

from ingestion import bronze_bootstrap as bronze
from ingestion import bronze_merge as merge
from ingestion import raw_pilot as raw


class BronzeMergeTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.raw_file = self.root / "raw.parquet"
        self.client = Mock()
        self.fs = Mock()
        self.fs.open.side_effect = lambda _key, mode: self.raw_file.open(mode)

    def apply(self, source, batch, day, records, *, historical_observation=None, completed_at_utc=None):
        prefix = f"raw/year=2026/month=12/day={day:02}/source={source}/batch={batch}/"
        payloads = [json.dumps(record) for record in records]
        pq.write_table(pa.table({"payload_json": payloads}), self.raw_file)
        size = self.raw_file.stat().st_size
        self.client.head_object.return_value = {"ContentLength": size}
        manifest = {
            "status": "complete", "source": source, "batch_id": batch, "format": "parquet",
            "payload_column": "payload_json", "extracted_rows": len(records),
            "completed_at_utc": completed_at_utc or f"2026-12-{day:02}T13:00:00+00:00",
            "provenance": {"source": "api_ceara"} if source == "contratos" else {
                "source": "s3_publico", "object": "teste.csv", "sha256": "0" * 64,
            },
            "files": [{"key": prefix + "raw.parquet", "bytes": size, "rows": len(records)}],
        }
        if historical_observation:
            manifest["provenance"].update(
                mode="historical_window", inventory_id="inventario-teste",
                capture_completed_at_utc=historical_observation,
            )
        with (
            patch.object(merge.bronze, "BRONZE", str(self.root)),
            patch.object(merge.bronze, "storage_clients", return_value=(self.client, self.fs, {})),
            patch.object(merge.history, "manifest_reader", return_value=manifest),
        ):
            return merge.run(prefix + "_manifest.json", self.root)

    def snapshot(self, source):
        table = DeltaTable(str(self.root / source))
        return table.version(), table.to_pyarrow_table().to_pylist()

    def test_old_contract_and_same_timestamp_cannot_overwrite_latest_observation(self):
        source = "contratos"
        write_deltalake(str(self.root / source), pa.Table.from_pylist([], schema=bronze.schema(source)))
        old = {"id": 10, "valor": "50.00"}
        new = {"id": 10, "valor": "125.00"}
        self.assertEqual(self.apply(source, "a" * 32, 1, [old])["inserted"], 1)
        result = self.apply(source, "b" * 32, 3, [new, {"id": 20, "valor": "15.00"}])
        self.assertEqual((result["inserted"], result["updated"]), (1, 1))
        self.assertEqual(result["version_after"], self.snapshot(source)[0])
        self.assertEqual(self.apply(source, "c" * 32, 5, [new])["updated"], 1)
        before = self.snapshot(source)
        self.assertEqual(self.apply(source, "c" * 32, 5, [new])["unchanged"], 1)
        self.assertEqual(self.apply(source, "d" * 32, 5, [old])["unchanged"], 1)
        self.assertEqual(self.apply(source, "e" * 32, 4, [old])["unchanged"], 1)
        self.assertEqual(self.apply(source, "a" * 32, 1, [old])["unchanged"], 1)
        replay = self.apply(source, "f" * 32, 6, [old],
                            historical_observation="2026-12-02T13:00:00+00:00")
        self.assertEqual(replay["unchanged"], 1)
        self.assertEqual(self.snapshot(source), before)
        self.assertEqual(len(before[1]), 2)
        latest = next(r for r in before[1] if r["id"] == 10)
        self.assertEqual((json.loads(latest["payload_json"]), latest["_batch_id"]), (new, "c" * 32))

    def test_csv_merge_matches_year_and_code_and_rejects_duplicates(self):
        source = "unidades"
        write_deltalake(str(self.root / source), pa.Table.from_pylist([], schema=bronze.schema(source)))
        first = {"ano": "2025", "codigo": "001", "nome": "Anterior"}
        other = {"ano": "2026", "codigo": "001", "nome": "Outro exercício"}
        self.assertEqual(self.apply(source, "a" * 32, 1, [first, other])["inserted"], 2)
        fresh = {**first, "nome": "Atual"}
        self.assertEqual(self.apply(source, "b" * 32, 2, [fresh])["updated"], 1)
        before = self.snapshot(source)
        with self.assertRaisesRegex(raw.SourceError, "Chave repetida"):
            self.apply(source, "c" * 32, 3, [first, fresh])
        self.assertEqual(self.snapshot(source), before)
        self.assertEqual({(r["ano"], r["codigo"]): json.loads(r["payload_json"])["nome"] for r in before[1]},
                         {("2025", "001"): "Atual", ("2026", "001"): "Outro exercício"})

    def test_diverging_values_same_date_require_strictly_newer_timestamp(self):
        source = "contratos"
        write_deltalake(str(self.root / source), pa.Table.from_pylist([], schema=bronze.schema(source)))
        inicial = {"id": 30, "valor": "100.00"}
        divergente = {"id": 30, "valor": "250.00"}

        # Primeira observação do dia 10 às 13h UTC
        self.assertEqual(
            self.apply(source, "1" * 32, 10, [inicial], completed_at_utc="2026-12-10T13:00:00+00:00")["inserted"],
            1,
        )
        # Valor divergente na MESMA data e MESMO timestamp não sobrescreve (guarda estrita `>`)
        empate = self.apply(source, "2" * 32, 10, [divergente], completed_at_utc="2026-12-10T13:00:00+00:00")
        self.assertEqual((empate["updated"], empate["unchanged"]), (0, 1))
        rows_apos_empate = self.snapshot(source)[1]
        self.assertEqual(json.loads(rows_apos_empate[0]["payload_json"]), inicial)

        # Valor divergente na MESMA data com timestamp estritamente posterior atualiza o registro
        posterior = self.apply(source, "3" * 32, 10, [divergente], completed_at_utc="2026-12-10T18:00:00+00:00")
        self.assertEqual((posterior["updated"], posterior["unchanged"]), (1, 0))
        rows_apos_posterior = self.snapshot(source)[1]
        self.assertEqual(len(rows_apos_posterior), 1)
        self.assertEqual(json.loads(rows_apos_posterior[0]["payload_json"]), divergente)
