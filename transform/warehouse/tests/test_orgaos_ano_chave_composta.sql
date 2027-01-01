select
    ano,
    codigoorgao,
    count(*) as quantidade

from {{ ref('orgaos_ano') }}

group by ano, codigoorgao

having count(*) > 1