"""Carga sintética pequena para verificar o caminho das métricas no venv do dbt."""

import sys

import duckdb

threads = int(sys.argv[1])
if threads not in (1, 2):
    raise SystemExit("Use uma ou duas threads.")
with duckdb.connect(config={"threads": threads, "memory_limit": "128MiB"}) as db:
    resultado = db.execute("""
        SELECT SUM(valor) FROM (
            SELECT i % 1024 AS chave, SUM(i) AS valor
            FROM range(1000000) AS t(i) GROUP BY chave
        )
    """).fetchone()[0]
    if resultado != 499999500000:
        raise SystemExit("Total divergente")
    print(
        "DUCKDB_OK",
        *db.execute("SELECT current_setting('threads'), current_setting('memory_limit')").fetchone(),
    )
