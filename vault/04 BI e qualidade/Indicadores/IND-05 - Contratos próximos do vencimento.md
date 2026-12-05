---
id: "IND-05"
tipo: "indicador"
estado: "planejado"
resumo: "Quais contratos estão próximos do fim da vigência?"
tags:
  - "projeto/conecta-bi"
  - "area/bi"
  - "tema/indicadores"
  - "tema/temporal"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
aliases:
  - "IND-05"
  - "Quais contratos estão próximos do fim da vigência?"
pergunta: "Quais contratos estão próximos do fim da vigência?"
sprint: "[[Sprint 4 - Evolução e qualidade]]"
evidencias: []
---

# IND-05 - Contratos próximos do vencimento

## Pergunta do enunciado

Quais contratos estão próximos do fim da vigência? ^pergunta

## Especificação de trabalho

| Aspecto | Definição para refinamento |
| --- | --- |
| Unidade e grão | Relação de contratos e, se desejado, contagem distinta da mesma seleção. |
| Lógica conceitual | Comparar a data de fim da vigência com a referência D e a janela J aprovadas. Como proposta para teste, usar D ≤ fim ≤ D + J dias. Levar inclusividade e tratamento de vencidos/nulos para decisão. |
| Filtros e apresentação | Exibir D, a unidade de J e as faixas acordadas na página de vencimentos. Diferenciar data de referência e data da extração. |
| Teste sugerido | Com dados sintéticos, testar D−1, D, D+J, D+J+1 e fim ausente. Comparar a lista de chaves, além da contagem, entre Gold e BI. |
| Definições a confirmar | Data de referência, tamanho/unidade da janela, bordas, vigência alterada, vencidos e ausentes. |

## Rastreabilidade

O enunciado formula a pergunta na página 4. O PBB a distribui no marco [[Sprint 4 - Evolução e qualidade]]. A expressão DAX executável e o resultado de conciliação serão registrados com o modelo real. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]] · [[product_backlog_building|Product Backlog Building]] · [[Matriz de reconciliação]]

[[Q-05 - Referência e janela de vencimento]] · [[Q-02 - Grão, chaves e versão da fato]] · [[US-06 - Wireframe e regras temporais]] · [[US-17 - Contratos próximos do vencimento]]
