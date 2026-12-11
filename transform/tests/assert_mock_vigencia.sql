-- Cenário de Q-05: referência fixa, 30 dias, ambas as bordas inclusivas.
with resultado as (
    select
        count(*) as contratos,
        sum(valor_contratado) as total
    from {{ ref('mock_fct_contratos') }}
    where data_fim_vigencia between date '2026-12-11' and date '2027-01-10'
)
select *
from resultado
where contratos <> 3 or total <> 5400.00
