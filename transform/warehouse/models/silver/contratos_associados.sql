with anos_cadastro as (

    select distinct ano
    from {{ ref('unidades_gestoras_ano') }}

)

select
    c.*,

    year(c.data_assinatura) as ano_referencia,

    g.titulo as nome_gestora,
    g.codigoorgao as orgao_cadastro_gestora,

    a.ano is not null as cadastro_ano_disponivel,

    g.codigo is not null as gestora_encontrada,
    o.codigoorgao is not null as orgao_encontrado,

    case
        when g.codigo is not null
            and c.cod_orgao is not null
        then g.codigoorgao = c.cod_orgao
    end as par_gestora_orgao_coerente,

    case
        when c.data_assinatura is null
            then 'assinatura_invalida'
        when a.ano is null
            then 'sem_cobertura_temporal'
        when c.cod_orgao is null
            then 'codigo_orgao_ausente'
        when o.codigoorgao is null
            then 'orgao_nao_encontrado'
        else 'orgao_encontrado'
    end as situacao_vinculo_orgao

from {{ ref('contratos_correntes') }} as c

left join anos_cadastro as a
    on year(c.data_assinatura) = a.ano

left join {{ ref('unidades_gestoras_ano') }} as g
    on c.cod_gestora = g.codigo
    and year(c.data_assinatura) = g.ano

left join {{ ref('orgaos_ano') }} as o
    on c.cod_orgao = o.codigoorgao
    and year(c.data_assinatura) = o.ano