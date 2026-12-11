-- O relacionamento com as dimensões deve preservar linhas e valor.
with associado as (
    select
        count(*) as linhas,
        sum(f.valor_contratado) as total
    from {{ ref('mock_fct_contratos') }} as f
    inner join {{ ref('mock_dim_orgao') }} as o
        on f.sk_orgao = o.sk_orgao
    inner join {{ ref('mock_dim_fornecedor') }} as p
        on f.sk_fornecedor = p.sk_fornecedor
    inner join {{ ref('mock_dim_tempo') }} as t
        on f.sk_tempo = t.sk_tempo
)
select *
from associado
where linhas <> 8 or total <> 10400.00
