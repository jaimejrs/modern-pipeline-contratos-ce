-- Visão de qualidade. Nenhuma linha sem ISN é descartada silenciosamente.
select *  -- noqa: AM04
from {{ ref('stg_contratos') }}
where isn_sic is null
