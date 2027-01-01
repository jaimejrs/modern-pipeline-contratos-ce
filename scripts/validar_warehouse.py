"""Valida o warehouse em DuckDB local, com versões sintéticas da Bronze."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import duckdb


def preparar_bronze(banco):
    # A macro local substitui apenas a leitura do MinIO, sem editar os modelos.
    with duckdb.connect(str(banco)) as con:
        con.execute("""
            create table bronze_ci (
                origem varchar, versao integer, id bigint, ano varchar,
                codigo varchar, payload_json varchar
            );
            create macro delta_scan(caminho, version := 0) as table
            select id, ano, codigo, payload_json,
                   'inventario' as _inventory_id, 'arquivo' as _source_file,
                   'lote-' || versao as _batch_id, md5(payload_json) as _record_hash,
                   timestamp '2026-01-01' + versao * interval '1 day' as _observed_at,
                   timestamp '2026-02-01' + versao * interval '1 day' as _loaded_at
            from bronze_ci
            where origem = caminho and versao = version
        """)
        con.execute("""
            insert into bronze_ci values (
                's3://lake-dev/bronze/unidades', 0, null, '2025', '000001',
                '{"codigoorgao":"00000001","titulo":"Unidade fictícia"}'
            )
        """)
        for versao, isn, valor, financiador in [
            (0, "11", "100.0000", "A"),
            (1, "11", "200.1234", "A"),
            (2, "11", "200.1234", "B"),
            (3, "22", "200.1234", "B"),
        ]:
            dados = {
                "isn_sic": isn,
                "valor_contrato": valor,
                "cod_financiador": financiador,
                "cod_orgao": "00000001",
                "cod_gestora": "000001",
                "data_assinatura": "2025-02-01",
                "descricao_tipo": "CONTRATO",
            }
            con.execute(
                """
                insert into bronze_ci values
                ('s3://lake-dev/bronze/contratos', ?, 1, null, null, ?)
            """,
                [versao, json.dumps(dados)],
            )


def executar_dbt(projeto, etapa, versao, recusa=None):
    variaveis = {"versao_contratos": versao, "versao_unidades": 0}
    print(f"dbt {etapa} {variaveis}", flush=True)
    comando = [
        "dbt",
        etapa,
        "--profiles-dir",
        ".",
        "--vars",
        json.dumps(variaveis),
        "--no-use-colors",
        "--quiet",
    ]
    resultado = subprocess.run(
        comando, cwd=projeto, check=False, capture_output=True, text=True, encoding="utf-8"
    )
    if resultado.returncode:
        saida = resultado.stdout + resultado.stderr
        # Recusas intencionais podem encerrar o dbt com erro de negócio explícito.
        if recusa and resultado.returncode == 1 and recusa in saida:
            return
        raise RuntimeError(saida)


def estado(banco):
    with duckdb.connect(str(banco), read_only=True) as con:
        historico = con.sql("""
            select dbt_scd_id, dbt_valid_from, dbt_valid_to, isn_sic, valor_contrato
            from main_silver_historico.snap_contratos order by dbt_valid_from
        """).fetchall()
        atuais = con.sql("""
            select id_bronze, isn_sic, cast(valor_contrato as varchar), cod_financiador,
                   gestora_encontrada, orgao_encontrado
            from main_silver.contratos_elegiveis
        """).fetchall()
        return historico, atuais


def validar(projeto):
    banco = projeto / "ci.duckdb"
    (projeto / "profiles.yml").write_text(
        f"""conecta_bi_warehouse:
  target: ci
  outputs:
    ci:
      type: duckdb
      path: {json.dumps(banco.as_posix())}
      schema: main
      threads: 1
      settings:
        TimeZone: UTC
""",
        encoding="utf-8",
    )
    preparar_bronze(banco)
    executar_dbt(projeto, "parse", 0)
    erros = []
    for versao, valor, financiador in [(0, "100.0000", "A"), (1, "200.1234", "A")]:
        executar_dbt(projeto, "build", versao)
        historico, atuais = estado(banco)
        if len(historico) != versao + 1 or atuais != [
            (1, "11", valor, financiador, True, True)
        ]:
            erros.append(f"Posição ou histórico incorreto na v{versao}: {atuais}")

    executar_dbt(projeto, "build", 1)
    if estado(banco) != (historico, atuais):
        erros.append("Repetir v1 alterou o histórico ou a posição corrente.")

    executar_dbt(projeto, "build", 2)
    referencia = estado(banco)
    if referencia[1] != [(1, "11", "200.1234", "B", True, True)]:
        erros.append(
            "A atualização isolada de cod_financiador não chegou à posição corrente."
        )

    # Cada tentativa parte da mesma v2, mesmo se a anterior corromper a posição.
    copia = projeto / "referencia.duckdb"
    shutil.copyfile(banco, copia)
    for versao, recusa in [(0, "VERSAO_BRONZE_ANTIGA"), (3, "CONFLITO_ID_ISN")]:
        shutil.copyfile(copia, banco)
        executar_dbt(projeto, "build", versao, recusa)
        if estado(banco) != referencia:
            erros.append(
                f"{recusa}: a entrada alterou o histórico ou a posição corrente."
            )

    if erros:
        raise SystemExit("\n".join(erros))
    print("Warehouse aprovado nos ensaios de atualização, reexecução e identidade.")


if __name__ == "__main__":
    os.environ["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"
    with tempfile.TemporaryDirectory(prefix="warehouse_ci_") as pasta:
        projeto = Path(pasta) / "warehouse"
        shutil.copytree(
            Path("transform/warehouse"),
            projeto,
            ignore=shutil.ignore_patterns(
                "logs", "target", "*.duckdb*", "profiles.yml"
            ),
        )
        validar(projeto)
