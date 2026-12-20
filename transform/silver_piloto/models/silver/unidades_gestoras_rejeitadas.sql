select
    id_origem,
    ano,
    codigo,
    motivo_rejeicao
from {{ ref('stg_unidades_gestoras') }}
where motivo_rejeicao is not null
