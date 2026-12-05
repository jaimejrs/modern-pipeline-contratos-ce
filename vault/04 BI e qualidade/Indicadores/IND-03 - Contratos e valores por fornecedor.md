---
id: "IND-03"
tipo: "indicador"
estado: "planejado"
resumo: "Quais fornecedores possuem mais contratos e maiores valores?"
tags:
  - "projeto/conecta-bi"
  - "area/bi"
  - "tema/indicadores"
  - "tema/fornecedores"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
aliases:
  - "IND-03"
  - "Quais fornecedores possuem mais contratos e maiores valores?"
pergunta: "Quais fornecedores possuem mais contratos e maiores valores?"
sprint: "[[Sprint 3 - MVP do Power BI]]"
evidencias: []
---

# IND-03 - Contratos e valores por fornecedor

## Pergunta do enunciado

Quais fornecedores possuem mais contratos e maiores valores? ^pergunta

## Especificação de trabalho

| Aspecto | Definição para refinamento |
| --- | --- |
| Unidade e grão | Duas medidas por fornecedor. Quantidade de contratos distintos e valor contratado. |
| Lógica conceitual | Agrupar por identidade de fornecedor. Em cada grupo, contar chaves distintas de contrato e somar os valores elegíveis. As duas ordenações podem apontar líderes diferentes. |
| Filtros e apresentação | Oferecer ordenação por quantidade e por valor. Documentar como nulos, grafias diferentes e empates entram na apresentação. |
| Teste sugerido | Para um fornecedor, listar os contratos elegíveis e confrontar com as duas medidas. Verificar o total por agrupamento se a relação contrato–fornecedor permitir. |
| Definições a confirmar | Identificador de fornecedor, cardinalidade da relação e tratamento de cadastro ausente. |

## Rastreabilidade

O enunciado formula a pergunta na página 4. O PBB a distribui no marco [[Sprint 3 - MVP do Power BI]]. A expressão DAX executável e o resultado de conciliação serão registrados com o modelo real. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]] · [[product_backlog_building|Product Backlog Building]] · [[Matriz de reconciliação]]

[[Q-02 - Grão, chaves e versão da fato]] · [[IND-01 - Valor total contratado]] · [[US-15 - Medidas e painel do MVP]] · [[US-16 - Primeira conciliação]]
