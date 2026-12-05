---
id: "IND-02"
tipo: "indicador"
estado: "planejado"
resumo: "Quais órgãos concentram os maiores valores contratados?"
tags:
  - "projeto/conecta-bi"
  - "area/bi"
  - "tema/indicadores"
  - "tema/orgaos"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
aliases:
  - "IND-02"
  - "Quais órgãos concentram os maiores valores contratados?"
pergunta: "Quais órgãos concentram os maiores valores contratados?"
sprint: "[[Sprint 3 - MVP do Power BI]]"
evidencias: []
---

# IND-02 - Concentração por órgão

## Pergunta do enunciado

Quais órgãos concentram os maiores valores contratados? ^pergunta

## Especificação de trabalho

| Aspecto | Definição para refinamento |
| --- | --- |
| Unidade e grão | Valor contratado por órgão, ordenado pelo total. Participação percentual é uma extensão possível. |
| Lógica conceitual | Aplicar a mesma população do valor total, agrupar pela identidade de órgão na dimensão e ordenar em valor decrescente. Manter a categoria de chave -1 identificável. |
| Filtros e apresentação | O ranking pode mostrar os primeiros órgãos. Para conciliar o total, retirar o limite de exibição ou recuperar o restante. |
| Teste sugerido | A soma de todos os grupos, inclusive o sentinela, deve reproduzir IND-01 no mesmo filtro. Conferir se a junção ao cadastro alterou a contagem. |
| Definições a confirmar | Desempate do cadastro, exibição de empates e limite de Top N, caso o time o adote. |

## Rastreabilidade

O enunciado formula a pergunta na página 4. O PBB a distribui no marco [[Sprint 3 - MVP do Power BI]]. A expressão DAX executável e o resultado de conciliação serão registrados com o modelo real. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]] · [[product_backlog_building|Product Backlog Building]] · [[Matriz de reconciliação]]

[[Q-03 - Códigos e desempate do cadastro]] · [[IND-01 - Valor total contratado]] · [[IND-06 - Contratos sem órgão correspondente]] · [[US-15 - Medidas e painel do MVP]] · [[US-16 - Primeira conciliação]]
