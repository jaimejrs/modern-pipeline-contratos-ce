select
    ano,
    codigoorgao,
    count(*) as qtd_unidades_gestoras

from {{ ref('unidades_gestoras_ano') }}

group by
    ano,
    codigoorgao