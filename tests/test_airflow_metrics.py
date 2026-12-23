"""Verifica os limites dos logs da ingestão no Airflow."""

import json
import logging
import os
import sys
import unittest
from time import monotonic

from ingestion.airflow_metrics import emit_task, measure_batch, quiet_clients
from ingestion.raw_pilot import SourceUnavailable

MARKER = "marcador-sintetico-nao-publicavel"
PREFIX = f"raw/{MARKER}/batch={'a' * 32}/"
CONFIG = {"start_date": "2024-06-03", "end_date": "2024-06-03"}


class AirflowMetricsTests(unittest.TestCase):
    def test_logs_contain_only_explicit_fields_and_sanitized_categories(self):
        events = []
        started = monotonic()
        with measure_batch(events, "captura", "contratos", PREFIX, CONFIG) as sample:
            sample.update(rows=3, pages=1, reused=False, payload={"cpf": MARKER}, token=MARKER)
        with (
            self.assertRaisesRegex(SourceUnavailable, MARKER),
            measure_batch(events, "merge", "contratos", PREFIX, CONFIG),
        ):
            raise SourceUnavailable(MARKER)
        with self.assertLogs("ingestion.airflow_metrics", level="INFO") as logs:
            emit_task(events, "raw", 2, started, category="origem_transitoria")
        self.assertNotIn(MARKER, "\n".join(logs.output))
        capture, failed, end = (json.loads(line.split("metric ", 1)[1]) for line in logs.output)
        self.assertEqual((capture["batch_id"], capture["rows"], capture["attempt"]), ("a" * 32, 3, 2))
        self.assertEqual(capture["start_date"], CONFIG["start_date"])
        self.assertEqual(failed["category"], "origem_transitoria")
        self.assertEqual(failed["status"], "failed")
        self.assertNotIn("rows", failed)
        if sys.platform == "linux":
            self.assertGreater(end["rss_peak_mib"], 0)
            self.assertGreaterEqual(end["swap_mib"], 0)

    def test_client_output_is_discarded_even_when_the_client_fails(self):
        # Escreve pelos três caminhos que bibliotecas Python e nativas usam.
        old_level = logging.root.manager.disable
        with self.assertLogs("ingestion.airflow_metrics", level="WARNING") as logs:
            with self.assertRaisesRegex(RuntimeError, MARKER), quiet_clients():
                print(MARKER)
                print(MARKER, file=sys.stderr)
                os.write(2, MARKER.encode())
                logging.getLogger("ingestion.airflow_metrics").error("%s", MARKER)
                raise RuntimeError(MARKER)
            logging.getLogger("ingestion.airflow_metrics").warning("saida_restaurada")
        self.assertEqual(len(logs.output), 1)
        self.assertNotIn(MARKER, logs.output[0])
        self.assertEqual(logging.root.manager.disable, old_level)
