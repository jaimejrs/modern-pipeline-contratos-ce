"""Controles de retomada e concorrência da DAG Raw → Bronze."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from ingestion import raw_bronze as flow
from ingestion import raw_pilot as raw

PARAMS = {"start_date": "2024-06-03", "end_date": "2024-06-03", "max_pages": 10}


class RawBronzeTests(unittest.TestCase):
    def setUp(self):
        work = self.enterContext(tempfile.TemporaryDirectory())
        self.path = Path(work)
        self.enterContext(patch.dict(flow.os.environ, {
            "AIRFLOW_RAW_BRONZE_STATE_DIR": work, "APP_ENV": "dev", "MINIO_BUCKET_DEV": "lake-dev",
        }))

    def test_bad_parameters_fail_before_creating_state(self):
        bad = (
            {"start_date": "2024-06-31"},
            {"start_date": "2024-06-04"},
            {"start_date": "20240603"},
            {"max_pages": 0},
            {"max_pages": True},
            {"csv_object": "novo.csv"},
            {"csv_object": "../novo.csv", "csv_sha256": "a" * 64},
        )
        for overrides in bad:
            with self.subTest(**overrides), self.assertRaises(flow.RunRejected):
                flow.run_step("prepare", "run-a", PARAMS | overrides)
        self.assertEqual(list(self.path.iterdir()), [])

    def test_active_writer_and_unfinished_run_block_a_second_run(self):
        flow.run_step("prepare", "run-a", PARAMS)
        with flow.locked_state(self.path), self.assertRaisesRegex(raw.SourceError, "Outra tarefa"):
            flow.run_step("prepare", "run-b", PARAMS)
        with self.assertRaisesRegex(flow.RunRejected, "lote pendente"):
            flow.run_step("prepare", "run-b", PARAMS)
        with self.assertRaisesRegex(flow.RunRejected, "Parâmetros divergem"):
            flow.run_step("prepare", "run-a", PARAMS | {"max_pages": 17})
        flow.cancel_before_merge("run-a")
        with self.assertRaisesRegex(flow.RunRejected, "encerrada"):
            flow.run_step("raw", "run-a", PARAMS)
        flow.run_step("prepare", "run-b", PARAMS)

    def test_crash_after_manifest_reuses_the_capture_and_releases_the_next_run_after_merge(self):
        flow.run_step("prepare", "run-a", PARAMS)
        manifests = {}

        def publish_then_interrupt(source, **opts):
            prefix = opts["prefix"]
            manifests[prefix] = {
                "batch_id": prefix.split("batch=")[1].rstrip("/"),
                "source": "contratos", "status": "complete", "format": "parquet",
                "payload_column": "payload_json", "extracted_rows": 4,
                "provenance": {"source": "api_ceara", "mode": "signature_window", "max_pages": 10,
                               "start": "03/06/2024", "end": "03/06/2024"},
            }
            raise raw.SourceError("Perda de resposta após gravar manifesto")

        client = Mock()
        client.list_objects_v2.return_value = {"KeyCount": 0}
        with (
            patch.object(raw, "dev_client", return_value=client),
            patch.object(flow.raw_history, "manifest_reader", side_effect=lambda _, prefix: manifests.get(prefix)),
            patch.object(raw, "run", side_effect=publish_then_interrupt) as extract,
            patch.object(flow.bronze_merge, "run", side_effect=[
                raw.SourceError("Falha durante o MERGE"), {"version_after": 1},
            ]) as apply,
            patch.object(flow.bronze, "storage_clients", return_value=(None, None, {})),
            patch.object(flow.bronze, "DeltaTable", return_value=Mock(version=Mock(return_value=0))),
        ):
            with self.assertRaisesRegex(raw.SourceError, "Perda de resposta"):
                flow.run_step("raw", "run-a", PARAMS)
            expected = next(iter(manifests)) + "_manifest.json"
            self.assertEqual(flow.run_step("raw", "run-a", PARAMS)["contratos"]["manifest"], expected)
            extract.assert_called_once()
            with self.assertRaisesRegex(raw.SourceError, "Falha durante o MERGE"):
                flow.run_step("bronze", "run-a", PARAMS)
            with self.assertRaisesRegex(flow.RunRejected, "ainda não iniciou"):
                flow.cancel_before_merge("run-a")
            first = flow.run_step("bronze", "run-a", PARAMS)
            self.assertEqual(flow.run_step("bronze", "run-a", PARAMS), first)
            self.assertEqual([call.args for call in apply.call_args_list],
                             [(expected, self.path), (expected, self.path)])
            self.assertEqual(first["unidades"], {"version_after": 0, "reused": True})
        flow.run_step("prepare", "run-b", PARAMS)

    def test_partial_prefix_is_retired_without_promoting_or_mixing_its_parquet(self):
        flow.run_step("prepare", "run-a", PARAMS)
        client = Mock()
        client.list_objects_v2.return_value = {"KeyCount": 1}
        with (
            patch.object(raw, "dev_client", return_value=client),
            patch.object(flow.raw_history, "manifest_reader", return_value=None),
            patch.object(raw, "run") as extract,
            patch.object(flow.bronze_merge, "run") as apply,
        ):
            with self.assertRaisesRegex(raw.SourceError, "ausente após a captura"):
                flow.run_step("raw", "run-a", PARAMS)
            original = client.list_objects_v2.call_args.kwargs["Prefix"]
            fresh = extract.call_args.kwargs["prefix"]
            self.assertNotEqual(original, fresh)
            with self.assertRaisesRegex(raw.SourceError, "ausente antes do MERGE"):
                flow.run_step("bronze", "run-a", PARAMS)
            apply.assert_not_called()
            client.delete_object.assert_not_called()

    def test_optional_csv_must_match_the_approved_origin_before_either_merge(self):
        cfg = PARAMS | {"csv_object": "cadastro.csv", "csv_sha256": "A" * 64}
        flow.run_step("prepare", "run-csv", cfg)

        def manifest(_, prefix):
            source = prefix.split("/source=")[1].split("/")[0]
            origin = flow.source_origin(flow.validate_params(cfg), source)
            if source == "unidades":
                origin["sha256"] = "b" * 64
            return {
                "batch_id": prefix.split("batch=")[1].rstrip("/"), "source": source,
                "status": "complete", "format": "parquet", "payload_column": "payload_json",
                "provenance": origin,
            }

        with (
            patch.object(raw, "dev_client"),
            patch.object(flow.raw_history, "manifest_reader", side_effect=manifest),
            patch.object(flow.bronze_merge, "run") as apply,
            self.assertRaisesRegex(flow.RunRejected, "manifesto reservado diverge"),
        ):
            flow.run_step("bronze", "run-csv", cfg)
        apply.assert_not_called()
