FROM apache/airflow:3.4.0

COPY --chmod=0644 requirements-ingestion.txt /tmp/requirements-ingestion.txt
RUN pip install --no-cache-dir "apache-airflow==3.4.0" -r /tmp/requirements-ingestion.txt \
    && pip check

COPY --chmod=0644 transform/silver_piloto/requirements-piloto.txt /tmp/requirements-dbt.txt
RUN python -m venv /opt/airflow/dbt-venv \
    && /opt/airflow/dbt-venv/bin/pip install --no-cache-dir -r /tmp/requirements-dbt.txt \
    && /opt/airflow/dbt-venv/bin/pip check \
    && mkdir /opt/airflow/duckdb-extensions \
    && /opt/airflow/dbt-venv/bin/python -c "import duckdb; c = duckdb.connect(); c.execute(\"SET extension_directory='/opt/airflow/duckdb-extensions'\"); c.execute(\"INSTALL httpfs FROM 'https://extensions.duckdb.org'; INSTALL aws FROM 'https://extensions.duckdb.org'; INSTALL delta FROM 'https://extensions.duckdb.org'\")"

COPY --chmod=0755 ingestion /opt/airflow/project/ingestion
COPY --chmod=0755 airflow/dbt /opt/airflow/dbt-probe
ENV PYTHONPATH=/opt/airflow/project
