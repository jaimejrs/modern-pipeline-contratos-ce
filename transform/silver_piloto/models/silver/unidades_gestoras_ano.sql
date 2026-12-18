-- Consolida apenas duplicatas de negocio identicas [mesmos atributos].
-- Divergencias para a mesma chave sao bloqueadas por teste, sem desempate arbitrario.
select distinct
    ano, codigo, codigoorgao, titulo, sigla, tipo_ug, gestao, tipo_administracao
from {{ ref('stg_unidades_gestoras') }}
where motivo_rejeicao is null
