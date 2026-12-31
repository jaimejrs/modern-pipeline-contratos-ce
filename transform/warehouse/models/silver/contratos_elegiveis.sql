{{ config(materialized='view') }}

select *
from {{ ref('contratos_associados') }}

where upper(trim(descricao_tipo)) in (
    'CONTRATO',
    'CONTRATO DE RATEIO',
    'CONTRATO.SUBVENCAO'
)