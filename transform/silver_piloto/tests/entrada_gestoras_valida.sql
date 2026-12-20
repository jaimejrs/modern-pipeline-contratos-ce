select
    id_origem,
    ano,
    codigo,
    motivo_rejeicao
from {{ ref('unidades_gestoras_rejeitadas') }}
