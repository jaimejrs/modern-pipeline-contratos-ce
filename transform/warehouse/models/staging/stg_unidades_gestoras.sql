with origem as (

    select
        ano as ano_texto,
        codigo as codigo_texto,
        try_cast(payload_json as json) as dados,
        _inventory_id,
        _source_file,
        _batch_id,
        _record_hash,
        _observed_at,
        _loaded_at

    from delta_scan(
        's3://lake-dev/bronze/unidades',
        version => {{ var('versao_unidades') | int }}
    )

),

campos as (

    select
        *,
        json_extract_string(
            dados, '$.codigoorgao'
        ) as codigoorgao_texto,

        json_extract_string(dados, '$.titulo') as titulo,
        json_extract_string(dados, '$.sigla') as sigla,
        json_extract_string(dados, '$.tipoadministracao') as tipoadministracao,
        json_extract_string(dados, '$.tipoug') as tipoug,
        json_extract_string(dados, '$.gestao') as gestao

    from origem

)

select
    case
        when regexp_full_match(trim(ano_texto), '[0-9]{4}')
            then try_cast(trim(ano_texto) as integer)
    end as ano,

    case
        when regexp_full_match(trim(codigo_texto), '[0-9]{6}')
            then trim(codigo_texto)
    end as codigo,

    case
        when regexp_full_match(trim(codigoorgao_texto), '[0-9]{8}')
            then trim(codigoorgao_texto)
    end as codigoorgao,

    titulo,
    sigla,
    tipoadministracao,
    tipoug,
    gestao,

    ano_texto,
    codigo_texto,
    codigoorgao_texto,

    _inventory_id,
    _source_file,
    _batch_id,
    _record_hash,
    _observed_at,
    _loaded_at

from campos