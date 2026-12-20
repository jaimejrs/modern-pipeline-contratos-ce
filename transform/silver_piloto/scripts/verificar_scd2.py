"""Ensaio reproduzivel com dados ficticios e banco separado em target/."""

import csv
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import duckdb

PROJECT = Path(__file__).resolve().parents[1]
CONTRACT_FIELDS = [
    "id", "isn_sic", "num_contrato", "cod_gestora", "cod_orgao",
    "cod_secretaria", "cod_concedente", "plain_cpf_cnpj_financiador",
    "descricao_nome_credor", "descricao_tipo", "descricao_situacao",
    "descricao_modalidade", "descricao_objeto", "data_assinatura", "data_inicio",
    "data_termino", "data_termino_original", "data_rescisao", "valor_contrato",
    "updated_at",
]
UNIT_FIELDS = [
    "id", "ano", "codigo", "codigoorgao", "titulo", "sigla",
    "tipoug", "gestao", "tipoadministracao",
]


def write_csv(path, fields, rows, delimiter):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, delimiter=delimiter)
        writer.writeheader()
        writer.writerows(rows)


def main():
    (PROJECT / "target").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ensaio_scd2_", dir=PROJECT / "target") as tmp:
        folder = Path(tmp)
        contracts, units = folder / "contratos.csv", folder / "gestoras.csv"
        database = folder / "ensaio.duckdb"
        environment = {
            **os.environ,
            "DBT_CONTRATOS_CSV": str(contracts),
            "DBT_GESTORAS_CSV": str(units),
            "DBT_DUCKDB_PATH": str(database),
            "DBT_SEND_ANONYMOUS_USAGE_STATS": "false",
            "PYTHONIOENCODING": "utf-8",
        }

        def execute(expected_success=True):
            completed = subprocess.run(
                [sys.executable, str(PROJECT / "scripts/executar_piloto.py")],
                cwd=PROJECT, env=environment, capture_output=True, text=True,
                encoding="utf-8", errors="replace",
                check=False,
            )
            if (completed.returncode == 0) != expected_success:
                raise AssertionError(completed.stdout[-10000:] + completed.stderr[-3000:])

        def query(sql):
            with duckdb.connect(str(database), read_only=True) as connection:
                return connection.execute(sql).fetchall()

        contract = {
            "id": "1", "isn_sic": "000123", "num_contrato": "",
            "cod_gestora": "000001", "cod_orgao": "00000001",
            "descricao_tipo": "CONTRATO", "descricao_situacao": "EM EXECUCAO",
            "descricao_nome_credor": "Fornecedor ficticio",
            "data_assinatura": "2026-11-01", "data_inicio": "0001-01-01",
            "data_termino": "", "valor_contrato": "100.00",
            "updated_at": "2026-11-01 10:00:00",
        }
        unit = {
            "id": "1", "ano": "2026", "codigo": "000001",
            "codigoorgao": "00000001", "titulo": "Unidade ficticia",
        }
        # IDs tecnicos distintos; mesmo conteudo de negocio: apenas uma UG anual.
        prior_unit = {**unit, "id": "3", "ano": "2025",
                      "codigoorgao": "00000002", "titulo": "Unidade anterior ficticia"}
        write_csv(units, UNIT_FIELDS, [unit, {**unit, "id": "2"}, prior_unit], ",")
        write_csv(contracts, CONTRACT_FIELDS, [contract], ";")
        execute()
        assert query("select isn_sic,cod_orgao,cast(valor_contrato as varchar),"
                     "data_inicio,alerta_data_sentinela from main_silver.contratos_correntes") == [
                         ("000123", "00000001", "100.00", None, True)]
        assert query("select count(*) from main_silver.unidades_gestoras_ano") == [(2,)]
        assert query(
            "select ano_referencia, nome_gestora, orgao_cadastro, gestora_encontrada, "
            "orgao_encontrado from main_silver.contratos_associados"
        ) == [(2026, "Unidade ficticia", "00000001", True, True)]
        execute()
        assert query("select count(*) from main_silver_historico.snap_contratos") == [(1,)]

        # O ano 0001 inteiro significa ausencia. Representacoes diferentes
        # nao devem abrir outra versao quando o conteudo normalizado nao muda.
        contract.update(
            data_inicio="0001-12-31", data_termino="0001-05-20",
            data_termino_original="0001-12-31", data_rescisao="0001-03-15",
        )
        write_csv(contracts, CONTRACT_FIELDS, [contract], ";")
        execute()
        assert query(
            "select data_inicio, data_termino, data_termino_original, data_rescisao, "
            "alerta_data_sentinela, motivo_rejeicao from main_silver.stg_contratos"
        ) == [(None, None, None, None, True, None)]
        assert query("select count(*) from main_silver_historico.snap_contratos") == [(1,)]
        print("OK: outras datas do ano 0001 viram NULL com alerta, sem nova versao.")

        # Mudanca apenas em ID e timestamp de origem nao abre uma versao.
        contract.update(id="9", updated_at="2026-11-02 10:00:00")
        write_csv(contracts, CONTRACT_FIELDS, [contract], ";")
        execute()
        assert query("select count(*) from main_silver_historico.snap_contratos") == [(1,)]

        contract.update(
            valor_contrato="120.00", descricao_situacao="PRORROGADO",
            data_inicio="2026-11-15", data_termino="2027-11-01",
            data_termino_original="", data_rescisao="",
        )
        write_csv(contracts, CONTRACT_FIELDS, [contract], ";")
        execute()
        assert query("select cast(valor_contrato as varchar),dbt_valid_to is null "
                     "from main_silver_historico.snap_contratos order by dbt_valid_from") == [
                         ("100.00", False), ("120.00", True)]
        assert query(
            "select cast(data_inicio as varchar), cast(data_termino as varchar), "
            "data_termino_original, data_rescisao, alerta_data_sentinela "
            "from main_silver.stg_contratos"
        ) == [("2026-11-15", "2027-11-01", None, None, False)]
        execute()
        assert query("select count(*) from main_silver_historico.snap_contratos") == [(2,)]

        # Nova posicao parcial nao significa exclusao do instrumento ausente.
        other = {**contract, "id": "2", "isn_sic": "000456", "cod_orgao": "00000099"}
        write_csv(contracts, CONTRACT_FIELDS, [other], ";")
        execute()
        assert query("select count(*) from main_silver.contratos_correntes") == [(2,)]
        assert query(
            "select count(*), sum(valor_contrato), count(*) filter (where not orgao_encontrado) "
            "from main_silver.contratos_associados"
        ) == [(2, 240, 1)]
        assert query(
            "select cod_orgao, orgao_cadastro, gestora_encontrada, orgao_encontrado "
            "from main_silver.contratos_associados where isn_sic = '000456'"
        ) == [("00000099", None, True, False)]
        print("OK: associacao anual sem multiplicacao e orfao preservado.")

        # Entrada invalida bloqueia o fluxo antes do snapshot.
        for field, value, reason in [
            ("valor_contrato", "120.001", "valor_formato_ou_precisao_invalida"),
            ("data_assinatura", "data-invalida", "assinatura_ausente_ou_invalida"),
            ("data_assinatura", "0001-12-31", "assinatura_ausente_ou_invalida"),
            ("data_inicio", "2026-02-30", "data_opcional_invalida"),
            ("isn_sic", "", "isn_ausente"),
        ]:
            write_csv(contracts, CONTRACT_FIELDS, [{**contract, field: value}], ";")
            execute(expected_success=False)
            assert query("select motivo_rejeicao from main_silver.contratos_rejeitados") == [(reason,)]
            if field == "data_inicio":
                assert query(
                    "select data_inicio, alerta_data_sentinela from main_silver.stg_contratos"
                ) == [(None, False)]
            assert query("select count(*) from main_silver_historico.snap_contratos") == [(3,)]

        write_csv(contracts, CONTRACT_FIELDS, [contract, contract], ";")
        execute(expected_success=False)
        assert query("select count(*) from main_silver_historico.snap_contratos") == [(3,)]

        # Duplicatas divergentes de cadastro tambem precisam bloquear a execucao.
        write_csv(contracts, CONTRACT_FIELDS, [contract], ";")
        write_csv(units, UNIT_FIELDS, [unit, {**unit, "titulo": "Outro titulo ficticio"}], ",")
        execute(expected_success=False)
        assert query("select count(*) from main_silver_historico.snap_contratos") == [(3,)]
        print("OK: versoes, repeticao, metadados, zeros, datas, ausencia parcial, "
              "deduplicacao e bloqueios de qualidade.")


if __name__ == "__main__":
    main()
