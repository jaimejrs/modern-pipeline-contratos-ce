-- Uma linha por ano e codigo de orgao derivado do cadastro anual.
SELECT DISTINCT
    ano,
    codigoorgao AS cod_orgao
FROM {{ ref('unidades_gestoras_ano') }}
WHERE codigoorgao IS NOT NULL
