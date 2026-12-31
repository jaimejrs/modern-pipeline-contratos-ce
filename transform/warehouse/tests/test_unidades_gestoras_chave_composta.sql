select
    ano,
    codigo,
    count(*) as quantidade

from {{ ref('unidades_gestoras_ano') }}

group by ano, codigo

having count(*) > 1