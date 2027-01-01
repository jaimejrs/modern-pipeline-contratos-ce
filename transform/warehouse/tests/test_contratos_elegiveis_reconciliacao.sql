with esperados as (

    select
        isn_sic,
        count(*) as quantidade,
        sum(valor_contrato) as valor_total

    from {{ ref('contratos_correntes') }}

    where upper(trim(descricao_tipo)) in (
        'CONTRATO',
        'CONTRATO DE RATEIO',
        'CONTRATO.SUBVENCAO'
    )

    group by isn_sic

),

obtidos as (

    select
        isn_sic,
        count(*) as quantidade,
        sum(valor_contrato) as valor_total

    from {{ ref('contratos_elegiveis') }}

    group by isn_sic

)

select
    coalesce(e.isn_sic, o.isn_sic) as isn_sic,
    e.quantidade as quantidade_esperada,
    o.quantidade as quantidade_obtida,
    e.valor_total as valor_esperado,
    o.valor_total as valor_obtido

from esperados as e

full outer join obtidos as o
    on e.isn_sic = o.isn_sic

where e.quantidade is distinct from o.quantidade
    or e.valor_total is distinct from o.valor_total
    or o.quantidade <> 1