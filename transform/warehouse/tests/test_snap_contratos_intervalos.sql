with historico as (

    select
        isn_sic,
        dbt_valid_from,
        dbt_valid_to,

        row_number() over (
            partition by isn_sic
            order by dbt_valid_from, dbt_scd_id
        ) as ordem,

        lag(dbt_valid_to) over (
            partition by isn_sic
            order by dbt_valid_from, dbt_scd_id
        ) as fim_anterior

    from {{ ref('snap_contratos') }}

)

select *
from historico
where dbt_valid_from is null
   or dbt_valid_to <= dbt_valid_from
   or (
       ordem > 1
       and (
           fim_anterior is null
           or dbt_valid_from < fim_anterior
       )
   )