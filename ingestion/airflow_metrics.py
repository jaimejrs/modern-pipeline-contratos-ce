"""Métricas do Airflow com campos explícitos e sem saída bruta dos clientes."""

import json
import logging
import os
import re
import sys
from contextlib import ExitStack, contextmanager, redirect_stderr, redirect_stdout
from pathlib import Path
from time import monotonic

from botocore.exceptions import BotoCoreError, ClientError
from deltalake.exceptions import DeltaError

from ingestion.raw_pilot import SourceError, SourceUnavailable

LOG = logging.getLogger(__name__)
COUNTS = ("rows", "pages", "source_rows", "inserted", "updated", "unchanged", "version_before", "version_after")


def failure_category(exc):
    if isinstance(exc, SourceUnavailable):
        return "origem_transitoria"
    if isinstance(exc, (BotoCoreError, ClientError, DeltaError)):
        return "armazenamento"
    if isinstance(exc, SourceError):
        return "fonte_ou_conciliacao"
    if isinstance(exc, ValueError):
        return "execucao_rejeitada"
    return "falha_interna"


@contextmanager
def quiet_clients():
    """Restringe a saída direta e de bibliotecas ao processo isolado da tarefa."""
    log_level = logging.root.manager.disable
    with open(os.devnull, "w", encoding="utf-8") as sink, ExitStack() as cleanup:
        cleanup.callback(logging.disable, log_level)
        logging.disable(logging.CRITICAL)
        # Bibliotecas nativas podem escrever diretamente nos descritores.
        for fd in (1, 2):
            original = os.dup(fd)
            cleanup.callback(os.close, original)
            cleanup.callback(os.dup2, original, fd)
            os.dup2(sink.fileno(), fd)
        with redirect_stdout(sink), redirect_stderr(sink):
            yield


@contextmanager
def measure_batch(events, phase, source, prefix, config):
    started = monotonic()
    sample = {"prefix": prefix}
    event = {"event": "raw_bronze_batch", "phase": phase, "source": source,
             "start_date": config["start_date"], "end_date": config["end_date"]}
    try:
        yield sample
    except Exception as exc:
        event.update(status="failed", category=failure_category(exc))
        raise
    else:
        event["status"] = "ok"
        for key in COUNTS:
            value = sample.get(key)
            if type(value) is int and value >= 0:
                event[key] = value
        if type(sample.get("reused")) is bool:
            event["reused"] = sample["reused"]
    finally:
        match = re.search(r"/batch=([0-9a-f]{32})/$", sample["prefix"])
        if match:
            event["batch_id"] = match[1]
        event["duration_seconds"] = round(monotonic() - started, 3)
        events.append(event)


def memory_metrics():
    if sys.platform != "linux":
        return {}
    import resource

    values = {"rss_peak_mib": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 2)}
    try:
        status = Path("/proc/self/status").read_text(encoding="ascii")
        match = re.search(r"^VmSwap:\s+(\d+)\s+kB$", status, re.MULTILINE)
        if match:
            values["swap_mib"] = round(int(match[1]) / 1024, 2)
    except OSError:
        pass
    return values


def emit_task(events, step, attempt, started, *, category=None):
    for event in events:
        LOG.info("metric %s", json.dumps(event | {"step": step, "attempt": attempt}, sort_keys=True))
    summary = {"event": "raw_bronze_task", "status": "failed" if category else "ok",
               "step": step, "attempt": attempt, "duration_seconds": round(monotonic() - started, 3),
               **memory_metrics()}
    if category:
        summary["category"] = category
    LOG.log(logging.WARNING if category else logging.INFO, "metric %s", json.dumps(summary, sort_keys=True))
