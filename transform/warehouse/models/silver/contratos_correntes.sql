{{ config(materialized='view') }}

select *
from {{ ref('snap_contratos') }}
where dbt_valid_to is null