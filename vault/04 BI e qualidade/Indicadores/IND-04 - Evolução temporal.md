---
id: "IND-04"
tipo: "indicador"
estado: "planejado"
resumo: "Como as contratações evoluem ao longo do tempo?"
tags:
  - "projeto/conecta-bi"
  - "area/bi"
  - "tema/indicadores"
  - "tema/temporal"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
aliases:
  - "IND-04"
  - "Como as contratações evoluem ao longo do tempo?"
pergunta: "Como as contratações evoluem ao longo do tempo?"
sprint: "[[Sprint 3 - MVP do Power BI]]"
evidencias: []
---

# IND-04 - Evolução temporal

## Pergunta do enunciado

Como as contratações evoluem ao longo do tempo? ^pergunta

## Especificação de trabalho

| Aspecto | Definição para refinamento |
| --- | --- |
| Unidade e grão | Série por intervalo acordado. O PBB prevê evolução temporal. Valor e quantidade são duas leituras possíveis. |
| Lógica conceitual | Classificar os contratos pela data analítica aprovada e pelo calendário. Calcular o valor ou a quantidade escolhidos no catálogo por período, respeitando o mesmo grão. |
| Filtros e apresentação | Declarar o campo de data e o intervalo usado. Tratar períodos vazios e datas ausentes conforme regra explícita. |
| Teste sugerido | Selecionar um período do gráfico e comparar seu ponto com o DW. Para somar os períodos, verificar se cada contrato pertence a um único intervalo no recorte. |
| Definições a confirmar | Data que representa a contratação, periodicidade da série e quais medidas entrarão no gráfico. |

## Rastreabilidade

O enunciado formula a pergunta na página 4. O PBB a distribui no marco [[Sprint 3 - MVP do Power BI]]. A expressão DAX executável e o resultado de conciliação serão registrados com o modelo real. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]] · [[product_backlog_building|Product Backlog Building]] · [[Matriz de reconciliação]]

[[Q-04 - Data da evolução temporal]] · [[IND-01 - Valor total contratado]] · [[US-06 - Wireframe e regras temporais]] · [[US-15 - Medidas e painel do MVP]] · [[US-16 - Primeira conciliação]]
