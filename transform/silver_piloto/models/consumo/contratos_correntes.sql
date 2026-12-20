-- Uma versao corrente [ultima versao observada] por instrumento.
select *  -- noqa: AM04
from {{ ref('snap_contratos') }}
where dbt_valid_to is null
