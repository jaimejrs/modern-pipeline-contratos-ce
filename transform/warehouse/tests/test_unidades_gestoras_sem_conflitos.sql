select
    ano,
    codigo,
    count(*) as quantidade

from {{ ref('stg_unidades_gestoras') }}

group by ano, codigo

having count(*) > 1

    and (
        count(distinct (
            _record_hash,
            codigoorgao,
            titulo,
            sigla,
            tipoadministracao,
            tipoug,
            gestao
        )) > 1

        or count(_record_hash) <> count(*)
    )