with esperado as (

    select
        c.isn_sic,
        c.valor_contrato,

        not exists (
            select 1
            from {{ ref('orgaos_ano') }} as o
            where o.codigoorgao = c.cod_orgao
              and o.ano = year(c.data_assinatura)
        ) as sem_orgao,

        not exists (
            select 1
            from {{ ref('unidades_gestoras_ano') }} as g
            where g.codigo = c.cod_gestora
              and g.ano = year(c.data_assinatura)
        ) as sem_gestora

    from {{ ref('contratos_correntes') }} as c

),

obtido as (

    select
        isn_sic,
        valor_contrato,
        not orgao_encontrado as sem_orgao,
        not gestora_encontrada as sem_gestora

    from {{ ref('contratos_associados') }}

),

faltantes as (

    select * from esperado
    except all
    select * from obtido

),

indevidos as (

    select * from obtido
    except all
    select * from esperado

)

select * from faltantes

union all

select * from indevidos