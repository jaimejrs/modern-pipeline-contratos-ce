---
id: "CAT"
tipo: "catalogo"
estado: "documentado"
resumo: "Seis perguntas do enunciado e suas fichas de cálculo e aceite."
tags:
  - "projeto/conecta-bi"
  - "area/bi"
  - "tema/indicadores"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
---

# Catálogo das seis perguntas

| Pergunta | Ficha | Marco previsto |
| --- | --- | --- |
| Qual o valor total contratado no período? | [[IND-01 - Valor total contratado]] | Sprint 3, MVP |
| Quais órgãos concentram os maiores valores? | [[IND-02 - Concentração por órgão]] | Sprint 3, MVP |
| Quais fornecedores lideram em contratos e em valor? | [[IND-03 - Contratos e valores por fornecedor]] | Sprint 3, MVP |
| Como as contratações evoluem no tempo? | [[IND-04 - Evolução temporal]] | Sprint 3, MVP |
| Quais contratos se aproximam do fim da vigência? | [[IND-05 - Contratos próximos do vencimento]] | Sprint 4 |
| Quantos contratos ficam sem correspondência de órgão? | [[IND-06 - Contratos sem órgão correspondente]] | Sprint 4 |

O caso pede verificar a viabilidade de cada indicador após explorar a API. Cada ficha registra a pergunta exigida, a lógica sugerida, o teste de aceite e as definições em aberto. As expressões são conceituais até que o esquema real e a regra de negócio sejam validados. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]] · [[US-06 - Wireframe e regras temporais]]

O valor observado representa contratação. Demonstrar pagamentos exige dados próprios que sustentem o indicador. ^contratado

Para concluir o catálogo técnico, registrar a fórmula DAX usada no PBIP, filtros, unidade, versão do DW e evidência ligada à medida. O PBB situa o catálogo em `bi/catalogo_indicadores.md`. [[US-22 - Catálogo de indicadores e conciliação]] · [[Matriz de reconciliação]]
