-- Qualquer linha retornada faz o teste falhar e impede o fluxo de historico.
select
    id_origem,
    isn_sic,
    motivo_rejeicao
from {{ ref('contratos_rejeitados') }}
