select
    ano,
    codigo,
    codigoorgao,
    titulo,
    sigla,
    tipoadministracao,
    tipoug,
    gestao,
    _inventory_id,
    _source_file,
    _batch_id,
    _record_hash,
    _observed_at,
    _loaded_at

from {{ ref('stg_unidades_gestoras') }}

qualify row_number() over (
    partition by ano, codigo
    order by
        _observed_at desc nulls last,
        _loaded_at desc nulls last,
        _record_hash desc nulls last,
        _batch_id desc nulls last,
        _inventory_id desc nulls last,
        _source_file desc nulls last
) = 1