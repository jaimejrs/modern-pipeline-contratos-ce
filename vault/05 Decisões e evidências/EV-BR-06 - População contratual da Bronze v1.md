---
id: "EV-BR-06"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-26"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Vinculou a investigação das pendências e o cruzamento anual da EV-BR-07."
apoio_ia: "ChatGPT"
resumo: "A Bronze v1 tem 199.791 instrumentos elegíveis e R$ 110.822.959.240,69 pelas regras atuais. A classificação de 752 registros e um valor contratual exigem revisão."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-10 - Silver e cadastro de órgãos]]"
  - "[[US-11 - Histórico e camada Gold]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "Resultado agregado de perfil_populacao_bronze.py fornecido por Jaime em 26/12/2026."
  - "[[EV-BR-05 - Validação histórica de id e isn_sic]]"
  - "[[DEC-MOD-01 - Modelo Silver e Gold]]"
  - "[[EV-S3-01 - Perfil do cadastro de unidades gestoras]]"
  - "[[Matriz de reconciliação]]"
---

# EV-BR-06 - População contratual da Bronze v1

## Execução

Jaime executou `perfil_populacao_bronze.py` no `airflow-scheduler` com DuckDB 2.0.1 em 26/12/2026 às 14:07:37 UTC (11:07:37 em Fortaleza). A saída de `s3://lake-dev/bronze/contratos`, versão Delta 1, registrou `REVISAR_PERFIL` e `conciliacao_interna = true`. A soma por tipo, ano e situação foi conferida separadamente com os agregados enviados.

## Recorte e método

A leitura da posição completa encontrou 636.943 linhas, 636.943 IDs e 636.943 ISNs distintos, sem problemas de chave. Conforme a proposta da DEC-MOD-01, o perfil normaliza o tipo com TRIM e UPPER, considera contratos e rateios independentemente da situação, usa o ano civil de assinatura e soma `valor_contrato` em reais. A validação exige ponto decimal quando há fração, no máximo duas casas e conversão para DECIMAL(18,2). Datas inválidas ou do ano 0001 e valores inválidos impedem a entrada no conjunto elegível.

| Tipo após classificação | Linhas | Valores válidos | Soma dos valores válidos (R$) | Elegíveis |
| --- | ---: | ---: | ---: | ---: |
| CONTRATO | 182.058 | 182.057 | 110.272.915.877,72 | 182.057 |
| CONTRATO DE RATEIO | 17.734 | 17.734 | 550.043.362,97 | 17.734 |
| DESPESA SEM CONTRATO | 171 | 170 | 7.286.615,28 | 0 |
| DESPESA.SEM.INSTRUMENTO.CONTRATUAL | 436.228 | 436.228 | 8.916.367.425,84 | 0 |
| OUTROS_TIPOS | 752 | 752 | 3.889.294.989,99 | 0 |

**Fechamento da população.** 199.791 elegíveis + 436.399 despesas excluídas + 752 em revisão de tipo + 1 contrato com valor inválido = 636.943. O valor de uma das despesas excluídas também não passou na validação e já está contabilizado dentro das 436.399 despesas. A soma contratada considera apenas as duas primeiras categorias após validação.

| Verificação | Referência do perfil | Recontagem | Diferença |
| --- | ---: | ---: | ---: |
| Linhas por destino | 636.943 | 636.943 | 0 |
| Elegíveis por tipo, ano e situação, em cada agrupamento | 199.791 | 199.791 | 0 |
| Valor contratado em cada agrupamento (R$) | 110.822.959.240,69 | 110.822.959.240,69 | 0,00 |

### Cobertura temporal do cadastro

| Ano da assinatura | Contratos | Rateios | Total | Valor contratado (R$) |
| --- | ---: | ---: | ---: | ---: |
| Antes de 2022 | 98.811 | 39 | 98.850 | 61.940.564.463,56 |
| 2022 a 2026 | 83.246 | 17.695 | 100.941 | 48.882.394.777,13 |

Os anos anteriores a 2022 representam 49,48% das linhas elegíveis e 55,89% do valor. O CSV cobre 2022 a 2026. Os 100.941 registros desse intervalo ainda precisam do cruzamento por código. Manter o exercício sem cadastro separado do órgão ausente em ano coberto. Preservar todos os instrumentos elegíveis e seus valores nas duas situações.

### Elegíveis por ano de assinatura

A tabela reproduz apenas os anos presentes no resultado. Em 2026, o recorte vai até a captura disponível.

| Ano | Contratos | Rateios | Total | Valor contratado (R$) |
| --- | ---: | ---: | ---: | ---: |
| 2000 | 2 | 0 | 2 | 21.168,00 |
| 2001 | 1 | 0 | 1 | 4.540,60 |
| 2003 | 1 | 0 | 1 | 1.899.518,04 |
| 2004 | 1 | 0 | 1 | 2.384,48 |
| 2005 | 1 | 0 | 1 | 20.400,00 |
| 2006 | 511 | 0 | 511 | 97.792.776,37 |
| 2007 | 2.311 | 1 | 2.312 | 479.217.261,07 |
| 2008 | 4.489 | 0 | 4.489 | 1.976.822.467,21 |
| 2009 | 5.470 | 0 | 5.470 | 3.874.545.486,30 |
| 2010 | 4.768 | 0 | 4.768 | 3.438.623.647,01 |
| 2011 | 4.240 | 0 | 4.240 | 2.810.165.201,51 |
| 2012 | 4.505 | 0 | 4.505 | 3.002.186.477,08 |
| 2013 | 4.630 | 0 | 4.630 | 8.888.174.552,09 |
| 2014 | 6.985 | 0 | 6.985 | 5.285.917.168,05 |
| 2015 | 5.880 | 1 | 5.881 | 2.714.287.130,07 |
| 2016 | 6.421 | 0 | 6.421 | 3.973.949.252,87 |
| 2017 | 8.471 | 0 | 8.471 | 4.159.005.467,94 |
| 2018 | 9.409 | 0 | 9.409 | 5.771.047.624,01 |
| 2019 | 9.557 | 0 | 9.557 | 3.575.152.772,24 |
| 2020 | 9.324 | 1 | 9.325 | 4.842.601.193,75 |
| 2021 | 11.834 | 36 | 11.870 | 7.049.127.974,87 |
| 2022 | 15.048 | 263 | 15.311 | 7.197.094.891,73 |
| 2023 | 15.783 | 259 | 16.042 | 6.925.729.580,88 |
| 2024 | 15.704 | 752 | 16.456 | 14.419.430.559,58 |
| 2025 | 16.827 | 1.126 | 17.953 | 9.788.031.523,37 |
| 2026 | 19.884 | 15.295 | 35.179 | 10.552.108.221,57 |

O recorte de 2026 concentra 15.295 dos 17.734 rateios (86,25%). Os rateios explicam 14.169 dos 17.226 instrumentos adicionais sobre 2025. Conferir a classificação da fonte antes de interpretar a evolução do volume.

### Elegíveis por situação

| Situação agrupada pelo script | Total | Valor contratado (R$) |
| --- | ---: | ---: |
| CONCLUÍDO | 2.654 | 4.116.682.616,01 |
| EM EXECUÇÃO - NORMAL | 40.757 | 34.818.807.000,60 |
| OUTRAS_SITUACOES | 9.233 | 14.168.225.946,26 |
| RESCINDIDO | 1.253 | 2.675.892.852,55 |
| VENCIDO | 145.805 | 55.007.712.098,16 |
| VIGENTE | 89 | 35.638.727,11 |

## Conclusão

Usar **199.791 instrumentos e R$ 110.822.959.240,69** como referência provisória da Bronze v1 para a Silver e a Gold com os mesmos filtros. A conciliação entre camadas continua pendente. O perfil soma valores contratados, sem apurar pagamentos.

1. Abrir as descrições que o script agrupou em `OUTROS_TIPOS`. Os R$ 3.889.294.989,99 permanecem fora do total até revisão. Desagregar também as 9.233 linhas de `OUTRAS_SITUACOES`, já incluídas nos totais.
2. Identificar a causa do valor inválido do contrato, sem arredondar ou substituir por zero. Entre os 199.792 candidatos, nenhum apresentou assinatura ausente ou inválida, valor ausente ou negativo. Os 228 valores iguais a zero estão incluídos e requerem conferência.
3. Testar as duas associações anuais da US-10 sem multiplicar instrumentos. Reconciliar ISNs, linhas e centavos antes e depois. Caso mude alguma regra, registrar uma nova referência versionada.

**Seguimento em 26/12/2026.** [[EV-BR-07 - Associação anual da Bronze e exceções]] identificou o tipo CONTRATO.SUBVENCAO, detalhou as situações e frações de centavo e conciliou o vínculo anual na Bronze. As decisões de escopo e precisão ainda estão abertas.

Revisão humana pendente. [[Q-02 - Grão, chaves e versão da fato]] · [[Matriz de reconciliação]]
