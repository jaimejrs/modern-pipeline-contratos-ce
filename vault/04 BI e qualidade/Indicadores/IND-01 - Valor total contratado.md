---
id: "IND-01"
tipo: "indicador"
estado: "planejado"
resumo: "Qual é o valor total contratado no período analisado?"
tags:
  - "projeto/conecta-bi"
  - "area/bi"
  - "tema/indicadores"
  - "tema/valor"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
aliases:
  - "IND-01"
  - "Qual é o valor total contratado no período analisado?"
pergunta: "Qual é o valor total contratado no período analisado?"
sprint: "[[Sprint 3 - MVP do Power BI]]"
evidencias: []
---

# IND-01 - Valor total contratado

## Pergunta do enunciado

Qual é o valor total contratado no período analisado? ^pergunta

## Especificação de trabalho

| Aspecto | Definição para refinamento |
| --- | --- |
| Unidade e grão | Valor monetário dos contratos elegíveis. Apresentar a unidade e a escala verificadas na origem. |
| Lógica conceitual | Selecionar uma versão por contrato segundo o grão aprovado e somar o valor contratado no recorte. Aplicar período e filtros de órgão e fornecedor tanto na Gold quanto no BI. |
| Filtros e apresentação | Usar o cartão do período e exibir a data que define pertinência. Para o total geral, incluir a categoria de órgão ausente. |
| Teste sugerido | Comparar soma no DW e leitura do cartão. Em seleção de um único órgão, repetir a conferência mantendo o mesmo recorte. |
| Definições a confirmar | Campo físico do valor, precisão, data analítica, tratamento de nulos e versão elegível. |

## Rastreabilidade

O enunciado formula a pergunta na página 4. O PBB a distribui no marco [[Sprint 3 - MVP do Power BI]]. A expressão DAX executável e o resultado de conciliação serão registrados com o modelo real. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]] · [[product_backlog_building|Product Backlog Building]] · [[Matriz de reconciliação]]

[[Q-02 - Grão, chaves e versão da fato]] · [[Q-04 - Data da evolução temporal]] · [[US-15 - Medidas e painel do MVP]] · [[US-16 - Primeira conciliação]] · [[IND-06 - Contratos sem órgão correspondente]]
