"""Publica versões do snapshot de contratos em Delta, com um escritor por destino."""

from dataclasses import dataclass
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
from deltalake import CommitProperties, DeltaTable, write_deltalake
from deltalake.exceptions import TableNotFoundError
from pyarrow.dataset import Dataset

ISN = "isn_sic"
SCD = "dbt_scd_id"
INICIO = "dbt_valid_from"
FIM = "dbt_valid_to"
VALOR = "valor_contrato"
TIPO_VALOR = pa.decimal128(20, 4)


@dataclass(frozen=True)
class Resultado:
    versao: int
    inseridas: int
    encerradas: int


def _esquema_silver(esquema: pa.Schema) -> pa.Schema:
    """Amplia apenas o decimal do piloto, preservando os 16 dígitos inteiros."""
    indice = esquema.get_field_index(VALOR)
    if indice >= 0 and esquema.field(indice).type == pa.decimal128(18, 2):
        return esquema.set(indice, esquema.field(indice).with_type(TIPO_VALOR))
    return esquema


def _validar(lote: pa.Table) -> None:
    """Cada segmento de histórico deve ser contíguo e terminar em uma versão aberta."""
    nomes = lote.column_names
    if not lote.num_rows or len(nomes) != len(set(nomes)):
        raise ValueError("Lote vazio ou colunas repetidas")
    tipos = {
        ISN: pa.string(),
        SCD: pa.string(),
        INICIO: pa.timestamp("us"),
        FIM: pa.timestamp("us"),
        VALOR: TIPO_VALOR,
    }
    for nome, tipo in tipos.items():
        if nome not in nomes or lote[nome].type != tipo:
            raise ValueError(f"Tipo ou coluna incompatível: {nome}")
        if nome != FIM and lote[nome].null_count:
            raise ValueError(f"Campo obrigatório nulo: {nome}")
    for codigo in (
        "cod_orgao",
        "cod_gestora",
        "cod_concedente",
        "cod_secretaria",
        "documento_fornecedor",
    ):
        if codigo in nomes and lote[codigo].type != pa.string():
            raise ValueError(f"Código ou documento deve permanecer em texto: {codigo}")
    for chave in (ISN, SCD):
        limpa = pc.utf8_trim_whitespace(lote[chave])
        if not limpa.equals(lote[chave]) or pc.any(pc.equal(limpa, "")).as_py():
            raise ValueError("Chave vazia ou com espaços nas extremidades")
    if pc.count_distinct(lote[SCD]).as_py() != lote.num_rows:
        raise ValueError("Identificador SCD repetido")
    if pc.any(pc.less_equal(lote[FIM], lote[INICIO])).as_py():
        raise ValueError("Intervalo vazio ou invertido")

    ordem = lote.select([ISN, INICIO, FIM]).sort_by(
        [(ISN, "ascending"), (INICIO, "ascending")]
    )
    mesmo_isn = pc.equal(ordem[ISN][:-1], ordem[ISN][1:])
    fim_esperado = pc.if_else(mesmo_isn, ordem[INICIO][1:], None)
    if ordem[FIM][-1].is_valid or not fim_esperado.equals(ordem[FIM][:-1]):
        raise ValueError(
            "Intervalos não contíguos ou quantidade inválida de versões abertas"
        )


def _mudancas(dados: Dataset, lote: pa.Table) -> tuple[pa.Table, int, int]:
    if not _esquema_silver(dados.schema).equals(lote.schema):
        raise ValueError("Esquema diferente do histórico Delta")

    # Filtrar os blocos já lidos evita comparar estatísticas string_view do
    # delta-rs com chaves string do Arrow após um MERGE.
    blocos = []
    for bloco in dados.to_batches(use_threads=False):
        # Buscar também o ID da versão para detectar colisões entre ISNs.
        mascara = pc.or_(
            pc.is_in(bloco[ISN], value_set=lote[ISN]),
            pc.is_in(bloco[SCD], value_set=lote[SCD]),
        )
        if pc.any(mascara).as_py():
            blocos.append(bloco.filter(mascara))
    anteriores = pa.Table.from_batches(blocos, schema=dados.schema).cast(lote.schema)
    if anteriores.num_rows:
        _validar(anteriores)
    indices = pc.index_in(lote[SCD], value_set=anteriores[SCD])
    novas = lote.filter(pc.is_null(indices))
    if novas[FIM].null_count != novas.num_rows:
        raise ValueError("Versão fechada desconhecida. Processar os lotes em ordem")

    recebidas = lote.filter(pc.is_valid(indices))
    antigas = anteriores.take(pc.drop_null(indices))
    if not antigas.drop([FIM]).equals(recebidas.drop([FIM])):
        raise ValueError("Conteúdo divergente para uma versão SCD existente")

    # Uma reaplicação antiga pode trazer uma versão aberta que já foi encerrada.
    # Nunca reabri-la nem alterar uma data de encerramento já persistida.
    if pc.any(pc.not_equal(antigas[FIM], recebidas[FIM])).as_py():
        raise ValueError("Fim de versão já persistido com outra data")
    fechar = recebidas.filter(
        pc.and_(pc.is_null(antigas[FIM]), pc.is_valid(recebidas[FIM]))
    )

    sucessoras = novas.filter(pc.is_in(novas[ISN], value_set=anteriores[ISN]))
    encerramentos = fechar.select([ISN, FIM]).sort_by(ISN)
    inicios = sucessoras.select([ISN, INICIO]).rename_columns([ISN, FIM]).sort_by(ISN)
    if not encerramentos.equals(inicios):
        raise ValueError("A nova versão precisa encerrar a vigente no mesmo instante")
    return pa.concat_tables([fechar, novas]), novas.num_rows, fechar.num_rows


def _migrar_historico(
    tabela: DeltaTable, dados: Dataset, alteracoes: pa.Table, commit: CommitProperties
) -> None:
    """Troca o esquema e aplica a primeira mudança em um único commit Delta."""

    def blocos():
        # As alterações já incluem as linhas encerradas com o fim atualizado.
        for bloco in dados.to_batches(batch_size=32768, use_threads=False):
            substituidas = pc.is_in(bloco[SCD], value_set=alteracoes[SCD])
            mantidas = bloco.filter(pc.invert(substituidas))
            if mantidas.num_rows:
                yield mantidas.cast(alteracoes.schema)
        yield from alteracoes.to_batches(max_chunksize=32768)

    write_deltalake(
        tabela,
        pa.RecordBatchReader.from_batches(alteracoes.schema, blocos()),
        mode="overwrite",
        schema_mode="overwrite",
        commit_properties=commit,
    )


def persistir_historico(
    destino: str | Path,
    lote: pa.Table,
    *,
    id_lote: str,
    versao_bronze: int,
    criar: bool = False,
    storage_options: dict[str, str] | None = None,
) -> Resultado:
    """Recebe histórico inicial ou um passo do snapshot por ISN, sem excluir ausentes.

    Use criar=True apenas com o histórico inicial completo. Um destino já existente
    sempre passa pela validação incremental, inclusive em uma retomada da criação.
    A orquestração deve serializar os lotes e garantir a ordem das observações.
    O primeiro lote com mudanças em um histórico DECIMAL(18,2) regrava a tabela
    em blocos para DECIMAL(20,4). Repetições sem mudanças preservam a versão.
    """
    if (
        not isinstance(id_lote, str)
        or not id_lote.strip()
        or type(versao_bronze) is not int
        or versao_bronze < 0
    ):
        raise ValueError("Lote e versão Bronze são obrigatórios")
    # DuckDB pode inferir campos NOT NULL diferentes a cada exportação Parquet.
    lote = pa.Table.from_arrays(lote.columns, names=lote.column_names)
    esquema = _esquema_silver(lote.schema)
    if not lote.schema.equals(esquema):
        lote = lote.cast(esquema)
    _validar(lote)
    commit = CommitProperties(
        custom_metadata={"silver_lote": id_lote, "bronze_version": str(versao_bronze)},
        max_commit_retries=0,
    )
    try:
        tabela = DeltaTable(destino, storage_options=storage_options)
    except TableNotFoundError:
        if not criar:
            raise
        write_deltalake(
            destino,
            lote.to_reader(max_chunksize=32768),
            mode="error",
            storage_options=storage_options,
            commit_properties=commit,
        )
        return Resultado(0, lote.num_rows, 0)

    dados = tabela.to_pyarrow_dataset()
    alteracoes, inseridas, encerradas = _mudancas(dados, lote)
    if not alteracoes.num_rows:
        return Resultado(tabela.version(), 0, 0)

    ultimo = tabela.history(1)[0]
    if "bronze_version" not in ultimo:
        raise ValueError("Último commit sem versão Bronze. Reconciliar o destino")
    if versao_bronze < int(ultimo["bronze_version"]):
        raise ValueError("Lote atrasado com mudanças inéditas")

    if dados.schema.field(VALOR).type != TIPO_VALOR:
        _migrar_historico(tabela, dados, alteracoes, commit)
        return Resultado(tabela.version(), inseridas, encerradas)

    metricas = (
        tabela.merge(
            source=alteracoes,
            predicate="t.dbt_scd_id = s.dbt_scd_id AND t.isn_sic = s.isn_sic",
            source_alias="s",
            target_alias="t",
            commit_properties=commit,
        )
        .when_matched_update(
            updates={FIM: "s.dbt_valid_to"},
            predicate="t.dbt_valid_to IS NULL AND s.dbt_valid_to IS NOT NULL",
        )
        .when_not_matched_insert_all(predicate="s.dbt_valid_to IS NULL")
        .execute()
    )
    if (
        metricas["num_target_rows_inserted"],
        metricas["num_target_rows_updated"],
        metricas["num_target_rows_deleted"],
    ) != (inseridas, encerradas, 0):
        raise RuntimeError("Métricas divergentes após commit. Reconciliar o destino")
    return Resultado(tabela.version(), inseridas, encerradas)
