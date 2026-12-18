-- Uma versao corrente [ultima versao observada] por instrumento.
select *
from {{ ref('snap_contratos') }}
where dbt_valid_to is null
