{{ config(materialized='view') }}

select c.*
from {{ ref('stg_contratos') }} c
where not exists (
    select 1
    from {{ ref('contratos_rejeitados') }} r
    where r.id_bronze = c.id_bronze
)