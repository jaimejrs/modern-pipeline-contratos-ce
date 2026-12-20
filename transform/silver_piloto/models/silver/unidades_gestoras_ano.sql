-- Consolida apenas duplicatas de negocio identicas [mesmos atributos].
-- O teste bloqueia divergências na mesma chave.
select distinct
    ano,
    codigo,
    codigoorgao,
    titulo,
    sigla,
    tipo_ug,
    gestao,
    tipo_administracao
from {{ ref('stg_unidades_gestoras') }}
where motivo_rejeicao is null
