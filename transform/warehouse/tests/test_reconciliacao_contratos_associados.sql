with antes as (

    select
        count(*) as registros,
        count(distinct isn_sic) as isns_distintos,
        sum(valor_contrato) as total

    from {{ ref('contratos_correntes') }}

),

depois as (

    select
        count(*) as registros,
        count(distinct isn_sic) as isns_distintos,
        sum(valor_contrato) as total

    from {{ ref('contratos_associados') }}

)

select
    a.registros as registros_antes,
    d.registros as registros_depois,
    a.isns_distintos as isns_antes,
    d.isns_distintos as isns_depois,
    a.total as soma_antes,
    d.total as soma_depois

from antes as a
cross join depois as d

where a.registros <> d.registros
    or a.isns_distintos <> d.isns_distintos
    or d.registros <> d.isns_distintos
    or a.total is distinct from d.total