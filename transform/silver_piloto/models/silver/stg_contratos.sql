-- Tabela persistida que congela a entrada da execução antes do histórico.
{{ config(materialized='table') }}

with origem as (
    select * from read_csv(
        '{{ env_var("DBT_CONTRATOS_CSV") | replace("'", "''") }}',
        delim = ';', header = true, all_varchar = true
    )
),

limpos as (
    select
        nullif(trim(id), '') as id_origem,
        nullif(trim(isn_sic), '') as isn_sic,
        nullif(trim(num_contrato), '') as num_contrato,
        nullif(trim(cod_gestora), '') as cod_gestora,
        nullif(trim(cod_orgao), '') as cod_orgao,
        nullif(trim(cod_secretaria), '') as cod_secretaria,
        nullif(trim(cod_concedente), '') as cod_concedente,
        nullif(trim(plain_cpf_cnpj_financiador), '') as documento_fornecedor,
        nullif(trim(descricao_nome_credor), '') as nome_credor,
        nullif(trim(descricao_tipo), '') as descricao_tipo,
        nullif(trim(descricao_situacao), '') as descricao_situacao,
        nullif(trim(descricao_modalidade), '') as descricao_modalidade,
        nullif(trim(descricao_objeto), '') as descricao_objeto,
        nullif(trim(data_assinatura), '') as assinatura_texto,
        nullif(trim(data_inicio), '') as inicio_texto,
        nullif(trim(data_termino), '') as termino_texto,
        nullif(trim(data_termino_original), '') as termino_original_texto,
        nullif(trim(data_rescisao), '') as rescisao_texto,
        nullif(trim(valor_contrato), '') as valor_texto,
        try_cast(nullif(trim(updated_at), '') as timestamp)
            as atualizado_origem_em
    from origem
),

tipados as (
    select
        *,
        -- Uma data do ano 0001 representa ausência.
        case
            when year(try_cast(assinatura_texto as date)) = 1
                then null
            else try_cast(assinatura_texto as date)
        end as data_assinatura,
        case
            when year(try_cast(inicio_texto as date)) = 1
                then null
            else try_cast(inicio_texto as date)
        end as data_inicio,
        case
            when year(try_cast(termino_texto as date)) = 1
                then null
            else try_cast(termino_texto as date)
        end as data_termino,
        case
            when year(try_cast(termino_original_texto as date)) = 1
                then null
            else try_cast(termino_original_texto as date)
        end as data_termino_original,
        case
            when year(try_cast(rescisao_texto as date)) = 1
                then null
            else try_cast(rescisao_texto as date)
        end as data_rescisao,
        try_cast(valor_texto as decimal(18, 2)) as valor_contrato
    from limpos
)

select
    * exclude (
        assinatura_texto, inicio_texto, termino_texto,
        termino_original_texto, rescisao_texto, valor_texto
    ),
    case
        when isn_sic is null then 'isn_ausente'
        when data_assinatura is null then 'assinatura_ausente_ou_invalida'
        when valor_contrato is null then 'valor_ausente_ou_invalido'
        -- O CSV piloto usa ponto decimal. Bloqueia arredondamento silencioso.
        when not regexp_full_match(valor_texto, '[+-]?[0-9]+(\.[0-9]{1,2})?')
            then 'valor_formato_ou_precisao_invalida'
        when
            (
                inicio_texto is not null
                and try_cast(inicio_texto as date) is null
            )
            or (
                termino_texto is not null
                and try_cast(termino_texto as date) is null
            )
            or (
                termino_original_texto is not null
                and try_cast(termino_original_texto as date) is null
            )
            or (
                rescisao_texto is not null
                and try_cast(rescisao_texto as date) is null
            )
            then 'data_opcional_invalida'
    end as motivo_rejeicao,
    coalesce(year(try_cast(inicio_texto as date)) = 1, false)
    or coalesce(year(try_cast(termino_texto as date)) = 1, false)
    or coalesce(year(try_cast(termino_original_texto as date)) = 1, false)
    or coalesce(year(try_cast(rescisao_texto as date)) = 1, false)
        as alerta_data_sentinela,
    (cod_gestora is not null and not regexp_full_match(cod_gestora, '[0-9]{6}'))
    or (cod_orgao is not null and not regexp_full_match(cod_orgao, '[0-9]{8}'))
        as alerta_codigo_formato
from tipados
