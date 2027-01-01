{{ config(materialized='view') }}

select
    id_bronze,
    isn_sic,
    assinatura_texto,
    valor_texto,
    _batch_id,
    _source_file,

    case
        when isn_sic is null
            then 'isn_ausente'
        when data_assinatura is null
            then 'assinatura_invalida'
        when valor_contrato is null
            then 'valor_formato_ou_precisao_invalida'
    end as motivo_rejeicao

from {{ ref('stg_contratos') }}

where isn_sic is null
   or data_assinatura is null
   or valor_contrato is null