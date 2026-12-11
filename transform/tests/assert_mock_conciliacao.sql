-- Teste retorna linhas somente se a Gold sintética perder contratos ou valores.
with totais as (
    select
        count(*) as linhas,
        count(distinct isn_sic) as contratos,
        sum(valor_contratado) as total,
        sum(case when sk_orgao = -1 then valor_contratado else 0 end) as valor_orfao,
        sum(case when sk_orgao = -1 then 1 else 0 end) as contratos_orfaos
    from {{ ref('mock_fct_contratos') }}
)
select *
from totais
where linhas <> 8
    or contratos <> 8
    or total <> 10400.00
    or valor_orfao <> 1300.00
    or contratos_orfaos <> 2
