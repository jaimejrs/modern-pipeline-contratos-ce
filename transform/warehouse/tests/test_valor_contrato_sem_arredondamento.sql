select
    id_bronze,
    valor_texto,
    valor_contrato
from {{ ref('stg_contratos') }}
where valor_contrato is not null
    and (
        not coalesce(
            regexp_full_match(
                trim(valor_texto),
                '[+-]?[0-9]{1,16}([.][0-9]{1,4})?'
            ),
            false
        )
        or valor_contrato is distinct from
            try_cast(trim(valor_texto) as decimal(20, 4))
    )