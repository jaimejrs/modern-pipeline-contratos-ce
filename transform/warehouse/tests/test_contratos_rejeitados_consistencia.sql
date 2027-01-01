with esperado as (

    select
        id_bronze,

        case
            when isn_sic is null
                then 'isn_ausente'
            when data_assinatura is null
                then 'assinatura_invalida'
            when valor_contrato is null
                then 'valor_formato_ou_precisao_invalida'
            else 'aceito'
        end as classificacao

    from {{ ref('stg_contratos') }}

),

obtido as (

    select
        id_bronze,
        'aceito' as classificacao

    from {{ ref('contratos_para_snapshot') }}

    union all

    select
        id_bronze,
        motivo_rejeicao as classificacao

    from {{ ref('contratos_rejeitados') }}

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

select *, 'registro_faltante' as problema
from faltantes

union all

select *, 'registro_indevido' as problema
from indevidos