FROM apache/airflow:3.4.0

COPY requirements-ingestion.txt /tmp/requirements-ingestion.txt
RUN pip install --no-cache-dir "apache-airflow==3.4.0" -r /tmp/requirements-ingestion.txt \
    && pip check

COPY ingestion /opt/airflow/project/ingestion
ENV PYTHONPATH=/opt/airflow/project
