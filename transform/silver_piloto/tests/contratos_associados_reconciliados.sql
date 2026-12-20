-- Verifica perdas, duplicações ou alterações de valores
-- durante a associação dos instrumentos.

WITH antes AS (

    SELECT
        isn_sic,
        valor_contrato
    FROM {{ ref('contratos_correntes') }}

),

depois AS (

    SELECT
        isn_sic,
        valor_contrato
    FROM {{ ref('contratos_associados') }}

),

faltantes AS (

    SELECT * FROM antes
    EXCEPT ALL
    SELECT * FROM depois

),

extras AS (

    SELECT * FROM depois
    EXCEPT ALL
    SELECT * FROM antes

)

SELECT
    isn_sic,
    valor_contrato
FROM faltantes

UNION ALL

SELECT
    isn_sic,
    valor_contrato
FROM extras
