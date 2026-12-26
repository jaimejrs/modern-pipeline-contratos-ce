---
id: "EV-BR-08"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-26"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Conferiu a variação dos vínculos por tipo, a presença dos códigos em outros exercícios e as exceções."
apoio_ia: "ChatGPT"
resumo: "Os rateios explicam a alta de instrumentos sem órgão em 2026. Contratos comuns concentram 96,17% do valor sem órgão de 2022 a 2026."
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
  - "Agregados da execução de diagnostico_vinculos.py fornecidos por Jaime em 26/12/2026."
  - "[[EV-BR-06 - População contratual da Bronze v1]]"
  - "[[EV-BR-07 - Associação anual da Bronze e exceções]]"
  - "[[DEC-MOD-01 - Modelo Silver e Gold]]"
  - "[[Q-03 - Códigos e desempate do cadastro]]"
---

# EV-BR-08 - Diagnóstico dos vínculos e dos rateios

## Execução

Em 26/12/2026 às 15:24:31 UTC (12:24:31 em Fortaleza), Jaime executou `diagnostico_vinculos.py` no serviço `airflow-scheduler`. O resultado foi `DIAGNOSTICO_CONCILIADO` para contratos Delta v1 e unidades Delta v0 do `lake-dev`. A análise mantém o escopo provisório da EV-BR-06 e a associação por ano de assinatura da EV-BR-07. Os valores são contratados.

## Recorte e método

O script leu os 636.943 instrumentos da Bronze, separou contratos e rateios elegíveis e repetiu os dois vínculos anuais independentes. Para órgãos ausentes no ano da assinatura, consultou a presença do código no conjunto distinto de órgãos de todo o CSV. Essa segunda consulta apenas classifica a ausência. As contagens são de instrumentos por ISN, exceto onde indicado.

| Verificação | EV-BR-07 | Diagnóstico | Diferença |
| --- | ---: | ---: | ---: |
| Linhas e ISNs distintos após a associação | 199.791 | 199.791 | 0 |
| Valor contratado (R$) | 110.822.959.240,69 | 110.822.959.240,69 | 0,00 |
| Sem cobertura temporal | 98.850 | 98.850 | 0 |
| Órgão encontrado | 90.267 | 90.267 | 0 |
| Sem órgão em ano coberto | 10.674 | 10.674 | 0 |
| Valor sem órgão em ano coberto (R$) | 3.773.762.212,99 | 3.773.762.212,99 | 0,00 |

### Quantidade e valor por tipo

As taxas usam como denominador o número de instrumentos do mesmo tipo e período. Os 98.850 anteriores ao primeiro exercício do cadastro ficam fora desse cálculo. O ano de 2026 reflete a captura disponível.

| Ano | Tipo | Elegíveis | Sem órgão | Taxa | Valor sem órgão (R$) |
| --- | --- | ---: | ---: | ---: | ---: |
| 2022 | Contrato | 15.048 | 783 | 5,20% | 561.695.162,23 |
| 2022 | Rateio | 263 | 73 | 27,76% | 270.284,36 |
| 2023 | Contrato | 15.783 | 857 | 5,43% | 501.615.681,97 |
| 2023 | Rateio | 259 | 76 | 29,34% | 2.667.407,70 |
| 2024 | Contrato | 15.704 | 1.090 | 6,94% | 985.482.948,14 |
| 2024 | Rateio | 752 | 230 | 30,59% | 3.963.892,03 |
| 2025 | Contrato | 16.827 | 968 | 5,75% | 827.636.772,58 |
| 2025 | Rateio | 1.126 | 200 | 17,76% | 7.672.052,27 |
| 2026 | Contrato | 19.884 | 960 | 4,83% | 752.653.189,52 |
| 2026 | Rateio | 15.295 | 5.437 | 35,55% | 130.104.822,19 |
| 2022 a 2026 | Contrato | 83.246 | 4.658 | 5,60% | 3.629.083.754,44 |
| 2022 a 2026 | Rateio | 17.695 | 6.016 | 34,00% | 144.678.458,55 |

Entre 2025 e 2026, os rateios sem órgão passaram de 200 para 5.437 (+5.237) e os contratos comuns de 968 para 960 (-8). A variação líquida foi de 5.229 casos. Os rateios respondem por 84,99% dos 6.397 casos de 2026. Houve tanto aumento da quantidade de rateios quanto da taxa de ausência nessa categoria. Esses dados não estabelecem a causa administrativa.

Em 2026, contratos comuns representam 85,26% do valor sem órgão. Nos cinco exercícios, representam 96,17%. Priorizar rateios para reduzir o volume de pendências e contratos comuns para avaliar os maiores valores.

### Presença no cadastro

| Motivo entre os anos cobertos | Códigos distintos | Instrumentos | Valor (R$) |
| --- | ---: | ---: | ---: |
| Código presente apenas em outro exercício | 3 | 28 | 189.871.541,12 |
| Código ausente em todo o CSV | 31 | 10.646 | 3.583.890.671,87 |

O primeiro grupo representa apenas 28 instrumentos. Atribuir órgãos de outro exercício pode distorcer o histórico. No segundo, a falta de correspondência em qualquer ano disponível atinge 99,74% das ocorrências sem órgão. A ausência nesse CSV não comprova que o código de origem esteja errado.

Os 35 instrumentos com órgão e UG encontrados, mas com vínculo divergente, totalizam R$ 6.193.157,39. Todos compartilham uma combinação distinta de ano, órgão da API e órgão associado à UG no cadastro. Essa contagem não mede quantas UGs existem nessa combinação. Esses instrumentos já constam nos 90.267 com órgão encontrado.

### Concentração em 2026

| Código da API | Sem órgão | Rateios | Valor (R$) |
| --- | ---: | ---: | ---: |
| `24200184` | 1.897 | 1.704 | 274.687.731,44 |
| `24200214` | 1.343 | 1.143 | 219.033.341,17 |
| `24200204` | 937 | 771 | 141.392.969,70 |
| `24200224` | 526 | 502 | 31.377.725,81 |
| `24200234` | 286 | 244 | 16.932.011,22 |
| `24200424` | 280 | 220 | 80.267.215,79 |
| `24200314` | 190 | 139 | 22.480.498,78 |
| `10100013` | 172 | 154 | 25.858.240,45 |
| `24200364` | 124 | 114 | 1.903.416,13 |
| `24200334` | 100 | 89 | 3.964.150,92 |

Os três primeiros códigos concentram 4.177 casos (65,30%) e R$ 635.114.042,31 (71,95% do valor de 2026 sem órgão). Os dez somam 5.855 casos e R$ 817.897.301,41. Cada código listado apresenta uma UG distinta dentro de seu grupo. O resultado não permite concluir que essa UG é a mesma entre os grupos.

### Exceções da população

- Das 752 subvenções mantidas fora do total, 225 têm órgão encontrado (R$ 1.270.131.668,90) e 527 estão fora da cobertura (R$ 2.619.163.321,09). A associação não define o escopo de negócio. Manter a classificação separada até revisão.
- O contrato pendente e a despesa sem contrato de 2026 têm quatro casas decimais e fração não nula de centavo. Manter o valor de origem. Para o contrato, registrar a pendência de precisão e evitar arredondamento implícito. A despesa já está excluída por tipo.
- Os 228 valores zerados continuam incluídos na referência provisória.

## Conclusão

Na Silver, manter os códigos originais e os vínculos de órgão e UG separados. Registrar a ausência de cobertura, o código encontrado somente em outro ano e o código ausente em todo o CSV como motivos distintos. Tratar a divergência entre vínculos encontrados como alerta independente. Na Gold, preservar a chave desconhecida prevista na DEC-MOD-01 para ausência de órgão, com o motivo disponível para o IND-06.

A revisão humana deve confirmar a interpretação dos três códigos prioritários, o tratamento das subvenções e a política de precisão. O próximo teste de engenharia pode usar dados sintéticos em área isolada. Ainda é necessário conciliar a Silver e a Gold materializadas com a referência. [[Matriz de reconciliação]] · [[IND-06 - Contratos sem órgão correspondente]]
