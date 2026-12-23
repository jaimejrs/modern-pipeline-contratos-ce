"""Executa uma janela de contratos e, opcionalmente, um cadastro aprovado."""

from datetime import UTC, datetime, timedelta
from time import monotonic

from airflow.sdk import Param, dag, get_current_context, task
from airflow.sdk.exceptions import AirflowFailException


def execute(step):
    from ingestion.airflow_metrics import emit_task, failure_category, quiet_clients
    from ingestion.raw_bronze import RunRejected, run_step

    context = get_current_context()
    events = []
    started = monotonic()
    attempt = context["ti"].try_number
    try:
        with quiet_clients():
            run_step(step, context["run_id"], context["params"], events=events)
    except RunRejected as exc:
        category = failure_category(exc)
        emit_task(events, step, attempt, started, category=category)
        raise AirflowFailException(f"Etapa {step} recusada ({category})") from None
    except Exception as exc:  # noqa: BLE001 - Evita propagar detalhes de clientes externos ao log.
        category = failure_category(exc)
        emit_task(events, step, attempt, started, category=category)
        raise RuntimeError(f"Falha na etapa {step} ({category})") from None
    emit_task(events, step, attempt, started)


@dag(
    dag_id="raw_bronze_lake_dev",
    description="Ingestão por janela e MERGE Bronze no lake-dev",
    schedule=None,
    start_date=datetime(2026, 12, 21, tzinfo=UTC),
    catchup=False,
    max_active_runs=1,
    max_active_tasks=1,
    is_paused_upon_creation=True,
    tags=["conecta-bi", "lake-dev"],
    params={
        "start_date": Param(type="string", format="date", title="Assinatura inicial (inclusive)"),
        "end_date": Param(type="string", format="date", title="Assinatura final (inclusive)"),
        "max_pages": Param(type="integer", minimum=1, title="Limite de páginas"),
        "csv_object": Param(None, type=["null", "string"], title="Objeto CSV aprovado"),
        "csv_sha256": Param(None, type=["null", "string"], title="SHA-256 esperado"),
    },
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=1),
        "retry_exponential_backoff": True,
        "max_retry_delay": timedelta(minutes=5),
    },
)
def raw_bronze_lake_dev():
    @task
    def preparar():
        execute("prepare")

    @task
    def extrair_raw():
        execute("raw")

    @task
    def atualizar_bronze():
        execute("bronze")

    preparar() >> extrair_raw() >> atualizar_bronze()


raw_bronze_lake_dev()
