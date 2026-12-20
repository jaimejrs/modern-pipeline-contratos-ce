{{ config(materialized='table') }}

with origem as (
    select * from read_csv(
        '{{ env_var("DBT_GESTORAS_CSV") | replace("'", "''") }}',
        delim = ',', header = true, all_varchar = true
    )
),

tipados as (
    select
        nullif(trim(id), '') as id_origem,
        try_cast(nullif(trim(ano), '') as integer) as ano,
        nullif(trim(ano), '') as ano_texto,
        nullif(trim(codigo), '') as codigo,
        nullif(trim(codigoorgao), '') as codigoorgao,
        nullif(trim(titulo), '') as titulo,
        nullif(trim(sigla), '') as sigla,
        nullif(trim(tipoug), '') as tipo_ug,
        nullif(trim(gestao), '') as gestao,
        nullif(trim(tipoadministracao), '') as tipo_administracao
    from origem
)

select
    * exclude (ano_texto),
    case
        when
            ano is null or not regexp_full_match(ano_texto, '[0-9]{4}')
            or ano not between 1900 and 9999 then 'ano_ausente_ou_invalido'
        when codigo is null or not regexp_full_match(codigo, '[0-9]{6}')
            then 'codigo_gestora_ausente_ou_invalido'
        when
            codigoorgao is not null
            and not regexp_full_match(codigoorgao, '[0-9]{8}')
            then 'codigo_orgao_invalido'
    end as motivo_rejeicao
from tipados
