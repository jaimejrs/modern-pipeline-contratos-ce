---
id: "EV-MOD-02"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-19"
atualizado_por: "DA - Renan"
atualizado_em: "2026-12-19"
ultimo_resumo: "Registrou as chaves e a conciliacao das associacoes anuais no piloto Silver de novembro."
apoio_ia: "ChatGPT"
resumo: "Validação local de chaves, cobertura cadastral e cardinalidade da associação por ano de assinatura."
tags:
  - "projeto/conecta-bi"
  - "area/dados"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-10 - Silver e cadastro de órgãos]]"
  - "[[US-11 - Histórico e camada Gold]]"
responsaveis:
  - "DA - Renan"
fontes:
  - "[[DEC-MOD-01 - Modelo Silver e Gold]]"
  - "[[EV-MOD-01 - Ensaio de associação e totais]]"
  - "[[EV-S3-01 - Perfil do cadastro de unidades gestoras]]"
  - "[[Q-03 - Códigos e desempate do cadastro]]"
  - "DA - Renan, confirmação da referência anual e consultas locais em 19/12/2026."
---

# EV-MOD-02 - Associação anual da Silver piloto

## Execução

Em 19/12/2026, DA - Renan revisou os relacionamentos da Silver piloto usando consultas somente leitura no banco DuckDB local `silver_piloto_datas_corrigidas.duckdb`, gerado pela versão local do piloto com tratamento do ano sentinela. A conferência dos agregados foi repetida nesta sessão. Não houve alteração das fontes, modelos dbt ou histórico. Esta evidência complementa EV-MOD-01, que utilizou uma amostra distinta.

## Recorte e método

2.750 instrumentos da posição corrente de novembro de 2026, todos com assinatura no exercício de 2026, incluindo despesas e rateios. Cadastro anual com 5.023 registros, exercícios de 2022 a 2026. A população elegível da Gold ainda não foi aplicada.

Renan confirmou o ano da assinatura como referência cadastral em 19/12/2026, conforme a proposta de DEC-MOD-01. A aprovação pelos demais papéis e a equivalência semântica dos códigos ainda não foram registradas.

### 1. Granularidade e chaves

| Objeto | Grão e chave candidata | Linhas | Chaves distintas | Chaves nulas |
| --- | --- | ---: | ---: | ---: |
| contratos_correntes | Uma linha por instrumento, isn_sic | 2.750 | 2.750 | 0 |
| snap_contratos | Uma linha por versão, dbt_scd_id | 2.750 | 2.750 | 0 |
| unidades_gestoras_ano | Uma linha por ano e codigo | 5.023 | 5.023 | 0 |

O snapshot deste banco possui somente a versão inicial dos instrumentos. A unicidade observada não comprova a estabilidade de ISN entre lotes reais. A mesma chave de negócio pode se repetir no histórico quando há versões distintas.

O cadastro contém 670 pares distintos de (ano, codigoorgao) em 5.023 registros com órgão preenchido. Há 4.353 linhas excedentes nesse grão, pois diferentes gestoras podem pertencer ao mesmo órgão. Um JOIN direto pelo órgão no cadastro de unidades pode multiplicar instrumentos; projetar uma linha por ano e órgão evita esse problema. O título da unidade gestora não deve ser escolhido arbitrariamente como nome institucional do órgão.

### 2. Cobertura dos códigos

Consultas com EXISTS em todos os exercícios e posterior teste restrito ao ano de assinatura produziram, neste lote, os mesmos agregados:

| Associação | Instrumentos encontrados | Não encontrados |
| --- | ---: | ---: |
| Gestora: cod_gestora = codigo | 2.750 | 0 |
| Órgão: cod_orgao = codigoorgao | 1.609 | 1.141 |
| Par gestora e órgão na mesma linha cadastral | 1.609 | 1.141 |

Todos encontram gestora no ano de assinatura; 1.141 (41,49%) têm a gestora encontrada e o órgão de origem sem correspondência no cadastro anual. As consultas demonstram diferença de códigos, mas não explicam sua causa. A hipótese de níveis administrativos distintos permanece aberta; nenhuma correção por prefixo, secretaria ou pelo órgão cadastral da gestora está autorizada por essa evidência.

### 3. Reconciliação das associações independentes

Consulta saneada executada no piloto, com os dois vínculos separados e projeção única das chaves anuais de órgão:

```sql
WITH orgaos AS (
    SELECT DISTINCT ano, codigoorgao
    FROM main_silver.unidades_gestoras_ano
    WHERE codigoorgao IS NOT NULL
), associados AS (
    SELECT
        c.isn_sic,
        c.valor_contrato,
        c.cod_orgao,
        u.codigoorgao AS orgao_gestora,
        u.codigo IS NOT NULL AS gestora_encontrada,
        o.codigoorgao IS NOT NULL AS orgao_encontrado
    FROM main_silver.contratos_correntes c
    LEFT JOIN main_silver.unidades_gestoras_ano u
        ON c.cod_gestora = u.codigo
       AND YEAR(c.data_assinatura) = u.ano
    LEFT JOIN orgaos o
        ON c.cod_orgao = o.codigoorgao
       AND YEAR(c.data_assinatura) = o.ano
)
SELECT
    COUNT(*) AS linhas,
    COUNT(DISTINCT isn_sic) AS instrumentos,
    SUM(valor_contrato) AS valor,
    COUNT(*) FILTER (WHERE gestora_encontrada) AS gestoras_encontradas,
    COUNT(*) FILTER (WHERE orgao_encontrado) AS orgaos_encontrados,
    COUNT(*) FILTER (
        WHERE gestora_encontrada AND cod_orgao = orgao_gestora
    ) AS pares_coincidentes
FROM associados;
```

A referência anterior é a mesma contagem e soma em contratos_correntes, antes da associação.

| Métrica | Antes | Depois | Diferença |
| --- | ---: | ---: | ---: |
| Linhas | 2.750 | 2.750 | 0 |
| ISNs distintos | 2.750 | 2.750 | 0 |
| Valor contratado (todos os tipos) | R$ 745.880.773,83 | R$ 745.880.773,83 | R$ 0,00 |

## Conclusão

O ensaio satisfaz, neste recorte local, o critério de zero multiplicação das linhas e valores do vínculo previsto na US-10. Sustenta a separação da granularidade de unidades e órgãos e o uso do ano de assinatura nas duas associações. Os 1.141 instrumentos sem órgão devem permanecer na posição corrente; o desenho prevê a chave sentinela -1 na Gold para os órfãos elegíveis, sem substituição automática do código original. A quantidade final de órfãos da Gold depende da população elegível.

Próximos passos: revisar o significado de codigoorgao e os rótulos institucionais com a equipe, registrar a aprovação da referência anual, validar outros exercícios e implementar os vínculos nos modelos dbt. Testar também a identidade dos fornecedores e a seleção de versões elegíveis. A validação no MinIO/Delta Lake e a integração Gold permanecem pendentes.

Esta nota registra somente descobertas e evidências locais, sem promover a US-10, US-11 ou Q-03 a concluída ou aprovada. [[Registro de decisões e evidências]] · [[Matriz de reconciliação]]
