with versoes as (
    select
        isn_sic,
        dbt_scd_id,
        dbt_valid_from,
        dbt_valid_to,
        lead(dbt_valid_from) over (
            partition by isn_sic order by dbt_valid_from, dbt_scd_id
        ) as proximo_inicio
    from {{ ref('snap_contratos') }}
)

select
    isn_sic,
    dbt_scd_id
from versoes
where
    dbt_valid_from is null
    or dbt_valid_to <= dbt_valid_from
    or (
        proximo_inicio is not null
        and (dbt_valid_to is null or dbt_valid_to > proximo_inicio)
    )
