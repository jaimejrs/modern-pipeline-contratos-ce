---
id: "EV-MOD-01"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-13"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Comparou dois vínculos anuais e mediu a multiplicação no cadastro de gestoras."
apoio_ia: "ChatGPT"
resumo: "Ensaio de cardinalidade e reconciliação em 600 registros da API e 5.023 unidades-ano do CSV."
tags:
  - "projeto/conecta-bi"
  - "tema/evidencia"
  - "tema/conciliacao"
  - "area/dados"
historias:
  - "[[US-05 - Grão e modelo dimensional]]"
  - "[[US-10 - Silver e cadastro de órgãos]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "[[EV-API-01]]"
  - "[[EV-S3-01 - Perfil do cadastro de unidades gestoras]]"
  - "[[DEC-US06-MOCK-01 - Contrato da Gold sintética]]"
  - "[[Matriz de reconciliação]]"
---

# EV-MOD-01 - Ensaio de associação e totais

## Execução

Em 13/12/2026, entre 13h44 e 13h46 de Brasília, consulta direta às fontes públicas e ensaio local em DuckDB 2.0.1. Base documental e seeds no commit `b3b8b47`. Não houve leitura do MinIO nem publicação no Power BI. Parâmetros e endpoints em [escopo das fontes](../../docs/escopo_fontes.md). As respostas podem mudar entre consultas.

- API de contratos, páginas 1 e 2 de junho/2024, junho/2025 e novembro/2026, do primeiro ao último dia por assinatura, 100 linhas por página. Os envelopes informaram 5.245, 4.193 e 2.750 registros nos meses. SHA-256 das seis respostas concatenadas por ano e página crescentes `a964639393683fe531732c8792d9e7dc505dfbbd6603c74c8ace0eac932a9e35`.
- CSV integral `unidade_gestora_202612050722.csv`, SHA-256 `f93422a36ece9462672529695801796fbd89790b3383eba40a1171c4f21fd231`, igual ao de EV-S3-01. Leitura em texto.
- Controle independente com os quatro CSVs em `transform/seeds`, unidos pelas três chaves substitutas. Oito instrumentos fictícios somaram R$ 10.400,00. Dois órfãos somaram R$ 1.300,00. Três términos caíram entre 11/12/2026 e 10/01/2027, inclusive. O ensaio das seeds não cobre situações nem rescisões.

## Recorte e método

Os 600 registros têm 600 ISNs distintos. Há 251 contratos, 111 rateios e 238 despesas, das quais 237 sem instrumento contratual e uma sem contrato. A composição mudou em relação à EV-API-01. Os 111 rateios não têm `plain_num_contrato` preenchido. O campo `valor_contrato` coincide com `valor_original_concedente` nas 600 linhas e difere de `valor_atualizado_concedente` em 14. O término difere do original em 18. Há 375 documentos para 376 códigos de financiador no conjunto e 258 documentos distintos entre os elegíveis, antes de validar dígitos.

O cadastro tem 5.023 chaves distintas de (ano, codigo), 670 de (ano, codigoorgao) e 45 destas com mais de um título após aparar espaços e converter para maiúsculas. Em 2026, um único órgão aparece em 852 linhas. A multiplicidade é compatível com várias gestoras. Não descartar essas unidades como duplicatas.

Para reproduzir, projetar cada elemento de `data` em `api` com `isn_sic` e códigos como texto, `ano` pelos quatro primeiros caracteres de `data_assinatura`, `tipo` de `descricao_tipo` e `valor` de `valor_contrato` em DECIMAL(18,2). Carregar o CSV como `unidades`. Verificar as duas unicidades acima antes de comparar. Consulta principal executada no ensaio em memória, com saídas agregadas.

```sql
CREATE VIEW elegiveis AS
SELECT * FROM api WHERE tipo IN ('CONTRATO','CONTRATO DE RATEIO');
CREATE VIEW orgaos AS
SELECT ano, codigoorgao, count(DISTINCT upper(trim(titulo))) AS rotulos
FROM unidades GROUP BY ano, codigoorgao;
CREATE VIEW associado AS
SELECT e.*, o.codigoorgao AS orgao_encontrado, o.rotulos,
       u.codigoorgao AS orgao_da_ug
FROM elegiveis e
LEFT JOIN orgaos o ON o.ano=e.ano AND o.codigoorgao=e.cod_orgao
LEFT JOIN unidades u ON u.ano=e.ano AND u.codigo=e.cod_gestora;
SELECT 'antes',count(*),count(DISTINCT isn_sic),sum(valor) FROM elegiveis
UNION ALL
SELECT 'direto',count(*),count(DISTINCT isn_sic),sum(valor)
FROM elegiveis e LEFT JOIN unidades u ON u.ano=e.ano AND u.codigoorgao=e.cod_orgao
UNION ALL
SELECT 'separado',count(*),count(DISTINCT isn_sic),sum(valor) FROM associado;
SELECT ano, count(*),count(orgao_encontrado),count(orgao_da_ug),countif(orgao_da_ug=cod_orgao),
       countif(orgao_encontrado IS NULL),sum(valor) FILTER (WHERE orgao_encontrado IS NULL),
       countif(rotulos>1), sum(valor),countif(orgao_encontrado IS NOT NULL AND orgao_da_ug IS NULL)
FROM associado GROUP BY ROLLUP(ano) ORDER BY ano;
```

| Cenário | Linhas | ISNs distintos | Valor contratado (R$) |
| --- | ---: | ---: | ---: |
| Antes das junções | 362 | 362 | 140.251.922,33 |
| Junção direta por ano e órgão | 129.336 | 362 | 42.437.147.279,58 |
| Órgão agrupado e gestora em separado | 362 | 362 | 140.251.922,33 |

A junção correta tem diferença zero em linhas, ISNs e centavos. O agrupamento adicional por documento distinto e dia de assinatura também preservou 362 linhas e a soma. A contagem distinta sozinha não detecta a multiplicação.

| Amostra por assinatura | Elegíveis | UG encontrada | Órgão encontrado | Par exato | Sem órgão | Valor sem órgão (R$) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Jun/2024 | 78 | 77 | 75 | 74 | 3 | 9.081.843,00 |
| Jun/2025 | 85 | 85 | 83 | 83 | 2 | 603.270,25 |
| Nov/2026 | 199 | 199 | 145 | 145 | 54 | 2.535.678,28 |
| Total | 362 | 361 | 303 | 302 | 59 | 12.220.791,53 |

- Nos 200 registros de novembro antes do filtro, 146 pares coincidiram. A única despesa retirada tinha par correspondente. Os 54 casos restantes envolvem nove códigos de órgão, 43 rateios e 11 contratos. A coincidência de contagens com EV-S3-01 não prova identidade entre amostras.
- Nos três meses, os 59 elegíveis sem órgão tinham gestora localizada. Nenhum dos nove códigos ausentes apareceu em outro ano do CSV. A secretaria foi encontrada como código de órgão nos 59 casos, mas não coincidiu com o órgão da gestora em nenhum deles. Não há fundamento para substituir um pelo outro. Um contrato de 2024 tem órgão encontrado e gestora ausente.
- Dos 303 com órgão encontrado, 196 apontam para grupos com mais de um título. A ausência de nome inequívoco é um problema descritivo diferente da ausência do código. Três dos 362 têm mês de início diferente do mês de assinatura.

## Conclusão

Usar as duas chaves independentes de [[DEC-MOD-01 - Modelo Silver e Gold]]. Repetir no período completo, comparando também as chaves individuais, os órfãos e os valores por mês. A seleção das primeiras páginas não permite estimar taxas populacionais. Estabilidade do ISN, histórico entre lotes, semântica de ano e descrição oficial do órgão exigem validação adicional. Revisão de Dados, Engenharia e BI pendente. [[US-05 - Grão e modelo dimensional]] · [[Matriz de reconciliação]]
