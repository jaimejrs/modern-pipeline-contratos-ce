-- Associa os contratos correntes às unidades gestoras e aos órgãos
-- usando o ano de assinatura como referência cadastral.
-- Preserva contratos sem correspondência no cadastro.
-- O ano de assinatura evita associar o contrato a vários exercícios.
SELECT
    c.*,

    YEAR(c.data_assinatura) AS ano_referencia,

    u.codigo AS gestora_cadastro,
    u.titulo AS nome_gestora,
    u.codigoorgao AS orgao_da_gestora,

    o.cod_orgao AS orgao_cadastro,

    u.codigo IS NOT NULL AS gestora_encontrada,
    o.cod_orgao IS NOT NULL AS orgao_encontrado

FROM {{ ref('contratos_correntes') }} c

LEFT JOIN {{ ref('unidades_gestoras_ano') }} u
    ON c.cod_gestora = u.codigo
    AND YEAR(c.data_assinatura) = u.ano

LEFT JOIN {{ ref('orgaos_ano') }} o
    ON c.cod_orgao = o.cod_orgao
    AND YEAR(c.data_assinatura) = o.ano
