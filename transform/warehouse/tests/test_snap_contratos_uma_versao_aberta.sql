select
    isn_sic,
    count(*) filter (
        where dbt_valid_to is null
    ) as versoes_abertas
from {{ ref('snap_contratos') }}
group by isn_sic
having versoes_abertas <> 1
    or isn_sic is null