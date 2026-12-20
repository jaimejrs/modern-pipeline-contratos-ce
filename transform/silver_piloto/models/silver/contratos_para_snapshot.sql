-- Snapshot [historico de versoes] recebe somente registros aceitos.
select *  -- noqa: AM04
from {{ ref('stg_contratos') }}
where motivo_rejeicao is null
