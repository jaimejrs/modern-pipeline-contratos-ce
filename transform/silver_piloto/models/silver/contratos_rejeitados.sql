-- Quarentena [registros separados para investigar o motivo da rejeicao].
-- Exibe apenas identificadores e motivo; os campos de origem ficam no staging.
select
    id_origem,
    isn_sic,
    motivo_rejeicao
from {{ ref('stg_contratos') }}
where motivo_rejeicao is not null
