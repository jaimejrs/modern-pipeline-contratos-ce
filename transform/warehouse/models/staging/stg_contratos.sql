{{ config(materialized='table') }}

with origem as (

    select
        id as id_bronze,
        try_cast(payload_json as json) as dados,
        _inventory_id,
        _batch_id,
        _source_file,
        _record_hash,
        _observed_at,
        _loaded_at

    from delta_scan(
        's3://lake-dev/bronze/contratos',
        version => {{ var('versao_contratos') | int }}
    )

),

campos as (

    select
        id_bronze,
        json_extract_string(dados, '$.isn_sic') as isn_sic,
        json_extract_string(dados, '$.cod_orgao') as cod_orgao,
        json_extract_string(dados, '$.cod_gestora') as cod_gestora,
        json_extract_string(dados, '$.data_assinatura') as assinatura_texto,
        json_extract_string(dados, '$.valor_contrato') as valor_texto,
        json_extract_string(dados, '$.num_contrato') as num_contrato,
        json_extract_string(dados, '$.cod_secretaria') as cod_secretaria,
        json_extract_string(dados, '$.cod_concedente') as cod_concedente,
        json_extract_string(dados, '$.cod_financiador') as cod_financiador,
        json_extract_string(dados, '$.plain_cpf_cnpj_financiador') as documento_fornecedor_origem,
        json_extract_string(dados, '$.descricao_nome_credor') as nome_credor,
        json_extract_string(dados, '$.descricao_tipo') as descricao_tipo,
        json_extract_string(dados, '$.descricao_situacao') as descricao_situacao,
        json_extract_string(dados, '$.descricao_modalidade') as descricao_modalidade,
        json_extract_string(dados, '$.descricao_objeto') as descricao_objeto,
        json_extract_string(dados, '$.data_inicio') as inicio_texto,
        json_extract_string(dados, '$.data_termino') as termino_texto,
        json_extract_string(dados, '$.data_termino_original') as termino_original_texto,
        json_extract_string(dados, '$.data_rescisao') as rescisao_texto,
        _inventory_id,
        _batch_id,
        _source_file,
        _record_hash,
        _observed_at,
        _loaded_at

    from origem

)

select
    id_bronze,
    nullif(trim(isn_sic), '') as isn_sic,
    nullif(trim(cod_orgao), '') as cod_orgao,
    nullif(trim(cod_gestora), '') as cod_gestora,
    nullif(trim(num_contrato), '') as num_contrato,
    nullif(trim(cod_secretaria), '') as cod_secretaria,
    nullif(trim(cod_concedente), '') as cod_concedente,
    nullif(trim(cod_financiador), '') as cod_financiador,
    nullif(trim(documento_fornecedor_origem), '') as documento_fornecedor_origem,
    nullif(trim(nome_credor), '') as nome_credor,
    nullif(trim(descricao_tipo), '') as descricao_tipo,
    nullif(trim(descricao_situacao), '') as descricao_situacao,
    nullif(trim(descricao_modalidade), '') as descricao_modalidade,
    nullif(trim(descricao_objeto), '') as descricao_objeto,

    case
        when left(trim(assinatura_texto), 4) = '0001'
            then null
        else try_cast(left(trim(assinatura_texto), 10) as date)
    end as data_assinatura,

    case
        when regexp_full_match(
            trim(valor_texto),
            '[+-]?[0-9]{1,16}([.][0-9]{1,4})?'
        )
            then try_cast(trim(valor_texto) as decimal(20, 4))
    end as valor_contrato,
    case
        when left(trim(inicio_texto), 4) <> '0001'
            then try_cast(left(trim(inicio_texto), 10) as date)
    end as data_inicio,
    
    case
        when left(trim(termino_texto), 4) <> '0001'
            then try_cast(left(trim(termino_texto), 10) as date)
    end as data_termino,
    
    case
        when left(trim(termino_original_texto), 4) <> '0001'
            then try_cast(left(trim(termino_original_texto), 10) as date)
    end as data_termino_original,
    
    case
        when left(trim(rescisao_texto), 4) <> '0001'
            then try_cast(left(trim(rescisao_texto), 10) as date)
    end as data_rescisao,
    
    inicio_texto,
    termino_texto,
    termino_original_texto,
    rescisao_texto,

    assinatura_texto,
    valor_texto,
    _inventory_id,
    _batch_id,
    _source_file,
    _record_hash,
    _observed_at,
    _loaded_at

from campos