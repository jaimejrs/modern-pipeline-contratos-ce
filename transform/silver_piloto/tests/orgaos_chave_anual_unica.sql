-- Verifica a unicidade da chave composta por ano e código do órgão.

SELECT
    ano,
    cod_orgao,
    COUNT(*) AS quantidade
FROM {{ ref('orgaos_ano') }}
GROUP BY ano, cod_orgao
HAVING COUNT(*) > 1
