"""Regressão da persistência SCD2 da US-11 em tabelas Delta locais e descartáveis."""

import tempfile
import unittest
from datetime import datetime
from decimal import Decimal

import pyarrow as pa
from deltalake import CommitProperties, DeltaTable, write_deltalake
from deltalake.exceptions import TableNotFoundError

from ingestion.silver_delta import Resultado, persistir_historico

ESQUEMA = pa.schema(
    [
        ("isn_sic", pa.string()),
        ("dbt_scd_id", pa.string()),
        ("valor_contrato", pa.decimal128(20, 4)),
        ("dbt_valid_from", pa.timestamp("us")),
        ("dbt_valid_to", pa.timestamp("us")),
    ]
)


def versao(isn, chave, valor, inicio, fim=None):
    return {
        "isn_sic": isn,
        "dbt_scd_id": chave,
        "valor_contrato": Decimal(valor),
        "dbt_valid_from": datetime(2026, 1, inicio),
        "dbt_valid_to": datetime(2026, 1, fim) if fim else None,
    }


def lote(*linhas):
    return pa.Table.from_pylist(list(linhas), schema=ESQUEMA)


class TestSilverDelta(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pasta = tmp.name
        self.original = versao("0001", "A", "100.10", 1)
        self.estavel = versao("0002", "B", "25.50", 1)
        self.fechada = versao("0001", "A", "100.10", 1, 2)
        self.corrigida = versao("0001", "C", "100.11", 2)
        self.ajuste = lote(self.fechada, self.corrigida)
        self.inicial = lote(self.original, self.estavel)
        self.assertEqual(self.gravar(self.inicial, 0, criar=True), Resultado(0, 2, 0))

    def gravar(self, dados, bronze=1, criar=False):
        return persistir_historico(
            self.pasta,
            dados,
            id_lote=f"teste-{bronze}",
            versao_bronze=bronze,
            criar=criar,
        )

    def conferir(self, numero, *linhas):
        tabela = DeltaTable(self.pasta, version=numero)
        dados = tabela.to_pyarrow_dataset().to_table(use_threads=False)
        self.assertEqual(
            dados.schema.field("valor_contrato").type, pa.decimal128(20, 4)
        )
        self.assertCountEqual(dados.to_pylist(), linhas)

    def test_quatro_casas_na_criacao_correcao_e_reexecucao(self):
        primeira = versao("0003", "X", "9999999999999999.9999", 1)
        fechada = versao("0003", "X", "9999999999999999.9999", 1, 2)
        corrigida = versao("0003", "Y", "9999999999999999.9998", 2)
        negativa = versao("0004", "Z", "-0.0001", 1)
        with tempfile.TemporaryDirectory() as pasta:
            self.pasta = pasta
            self.gravar(lote(primeira, negativa), 0, criar=True)
            ajuste = lote(fechada, corrigida)
            self.assertEqual(self.gravar(ajuste), Resultado(1, 1, 1))
            self.assertEqual(self.gravar(ajuste), Resultado(1, 0, 0))
            self.conferir(0, primeira, negativa)
            self.conferir(1, fechada, corrigida, negativa)

    def test_migra_duas_casas_com_correcao_sem_perder_outros_isns(self):
        antigo = self.inicial.cast(
            ESQUEMA.set(2, pa.field("valor_contrato", pa.decimal128(18, 2)))
        )
        with tempfile.TemporaryDirectory() as pasta:
            self.pasta = pasta
            write_deltalake(
                pasta,
                antigo,
                commit_properties=CommitProperties(
                    custom_metadata={"bronze_version": "2"}
                ),
            )
            self.assertEqual(self.gravar(antigo, 2), Resultado(0, 0, 0))
            corrigida = versao("0001", "C", "100.1001", 2)
            ajuste = lote(self.fechada, corrigida)
            with self.assertRaisesRegex(ValueError, "atrasado"):
                self.gravar(ajuste, 1)
            self.assertEqual(DeltaTable(pasta).version(), 0)
            self.assertEqual(self.gravar(ajuste, 3), Resultado(1, 1, 1))
            self.assertEqual(self.gravar(ajuste, 3), Resultado(1, 0, 0))
            self.assertEqual(self.gravar(antigo, 2), Resultado(1, 0, 0))
            self.conferir(1, self.fechada, corrigida, self.estavel)
            self.assertEqual(DeltaTable(pasta).history(1)[0]["bronze_version"], "3")
            anterior = DeltaTable(pasta, version=0).to_pyarrow_dataset()
            self.assertEqual(anterior.schema, antigo.schema)
            self.assertCountEqual(anterior.to_table().to_pylist(), antigo.to_pylist())
            encerrada = versao("0001", "C", "100.1001", 2, 3)
            atual = versao("0001", "D", "100.1002", 3)
            self.assertEqual(self.gravar(lote(encerrada, atual), 4), Resultado(2, 1, 1))
            self.conferir(2, self.fechada, encerrada, atual, self.estavel)

    def test_correcao_atomica_preserva_v0_e_outro_instrumento(self):
        self.assertEqual(self.gravar(self.ajuste), Resultado(1, 1, 1))
        self.conferir(0, self.original, self.estavel)
        self.conferir(1, self.fechada, self.corrigida, self.estavel)
        ultimo = DeltaTable(self.pasta).history(1)[0]
        self.assertEqual(ultimo["silver_lote"], "teste-1")
        self.assertEqual(ultimo["bronze_version"], "1")

    def test_retomada_da_criacao_e_do_merge_sem_commit_extra(self):
        self.assertEqual(self.gravar(self.inicial, 0, criar=True), Resultado(0, 0, 0))
        self.gravar(self.ajuste)
        self.assertEqual(self.gravar(self.ajuste), Resultado(1, 0, 0))
        self.assertEqual(DeltaTable(self.pasta).version(), 1)
        self.conferir(1, self.fechada, self.corrigida, self.estavel)

    def test_repetir_ajuste_ja_aplicado_nao_reabre_versao_antiga(self):
        self.gravar(self.ajuste)
        intermediaria = versao("0001", "C", "100.11", 2, 3)
        corrente = versao("0001", "D", "100.12", 3)
        self.assertEqual(
            self.gravar(lote(intermediaria, corrente), 2), Resultado(2, 1, 1)
        )
        self.assertEqual(self.gravar(self.ajuste, 1), Resultado(2, 0, 0))
        self.conferir(2, self.fechada, intermediaria, corrente, self.estavel)
        self.conferir(1, self.fechada, self.corrigida, self.estavel)

    def test_snapshot_completo_inclui_novo_isn_e_preserva_zeros(self):
        nova = versao("0003", "Z", "0.00", 3)
        snapshot = lote(nova, self.corrigida, self.estavel, self.fechada)
        self.assertEqual(self.gravar(snapshot), Resultado(1, 2, 1))
        self.assertEqual(self.gravar(snapshot), Resultado(1, 0, 0))
        self.conferir(1, self.fechada, self.corrigida, self.estavel, nova)

    def test_primeira_carga_pode_conter_historico(self):
        with tempfile.TemporaryDirectory() as pasta:
            with self.assertRaises(TableNotFoundError):
                persistir_historico(
                    pasta, self.ajuste, id_lote="inicial", versao_bronze=1
                )
            resultado = persistir_historico(
                pasta, self.ajuste, id_lote="inicial", versao_bronze=1, criar=True
            )
            self.assertEqual(resultado, Resultado(0, 2, 0))

    def test_parquet_com_nulabilidade_inferida_pelo_duckdb(self):
        campos = [f.with_nullable(f.name == "dbt_valid_to") for f in ESQUEMA]
        self.assertEqual(
            self.gravar(self.ajuste.cast(pa.schema(campos))), Resultado(1, 1, 1)
        )

    def test_recusa_lote_atrasado_com_novidade_antes_de_gravar(self):
        self.gravar(self.ajuste, 3)
        with self.assertRaisesRegex(ValueError, "atrasado"):
            self.gravar(lote(versao("0003", "Z", "1.00", 1)), 2)
        self.assertEqual(DeltaTable(self.pasta).version(), 1)

    def test_recusa_dados_invalidos_sem_gravacao_parcial(self):
        nova = versao("0003", "Z", "1.00", 1)
        for nome, invalido in {
            "duas abertas": lote(self.original, self.corrigida),
            "sem abertura": lote(self.fechada),
            "fim invertido": lote(versao("0001", "A", "100.10", 2, 1), self.corrigida),
            "lacuna": lote(self.fechada, versao("0001", "C", "100.11", 3)),
            "sobreposicao": lote(versao("0001", "A", "100.10", 1, 3), self.corrigida),
            "sem fechar vigente": lote(nova, self.corrigida),
            "fechamento desconhecido": lote(
                dict(self.fechada, dbt_scd_id="X"), self.corrigida
            ),
            "chave nula": lote(dict(nova, isn_sic=None)),
            "id vazio": lote(dict(nova, dbt_scd_id=" ")),
            "versao repetida": lote(nova, nova),
            "id de outro instrumento": lote(dict(nova, dbt_scd_id="A")),
            "alteracao retroativa": lote(
                nova, dict(self.original, valor_contrato=Decimal("11.00"))
            ),
            "mesmo SCD com quarta casa divergente": lote(
                dict(self.original, valor_contrato=Decimal("100.1001"))
            ),
            "tipo monetario": self.inicial.set_column(
                2, "valor_contrato", pa.array([100.1, 25.5])
            ),
            "quinta casa decimal": self.inicial.set_column(
                2,
                "valor_contrato",
                pa.array(
                    [Decimal("100.10001"), Decimal("25.50000")], pa.decimal128(21, 5)
                ),
            ),
            "esquema divergente": self.inicial.append_column("extra", pa.array([1, 2])),
            "lote vazio": lote(),
        }.items():
            with self.subTest(caso=nome), self.assertRaises(ValueError):
                self.gravar(invalido)
        self.assertEqual(DeltaTable(self.pasta).version(), 0)
        self.conferir(0, self.original, self.estavel)

    def test_codigo_numerico_nao_cria_destino(self):
        with tempfile.TemporaryDirectory() as pasta:
            entrada = self.inicial.append_column("cod_orgao", pa.array([1, 2]))
            with self.assertRaisesRegex(ValueError, "texto"):
                persistir_historico(
                    pasta, entrada, id_lote="novo", versao_bronze=0, criar=True
                )
            self.assertFalse(DeltaTable.is_deltatable(pasta))

    def test_correcao_em_duas_chaves_desordenadas_e_inclusao(self):
        lote_misto = lote(
            versao("0002", "E", "25.51", 4),
            self.corrigida,
            versao("0003", "F", "0.00", 2),
            self.fechada,
            versao("0002", "B", "25.50", 1, 4),
        )
        self.assertEqual(self.gravar(lote_misto), Resultado(1, 3, 2))
        self.assertEqual(self.gravar(lote_misto), Resultado(1, 0, 0))
        self.conferir(1, *lote_misto.to_pylist())

    def test_recusa_reescrita_do_fim_ja_persistido(self):
        self.gravar(self.ajuste)
        with self.assertRaisesRegex(ValueError, "outra data"):
            self.gravar(
                lote(
                    versao("0001", "A", "100.10", 1, 3),
                    versao("0001", "D", "100.12", 3),
                ),
                2,
            )
        self.assertEqual(DeltaTable(self.pasta).version(), 1)


if __name__ == "__main__":
    unittest.main()
