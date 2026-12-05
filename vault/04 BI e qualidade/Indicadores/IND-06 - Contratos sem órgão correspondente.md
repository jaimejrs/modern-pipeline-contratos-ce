---
id: "IND-06"
tipo: "indicador"
estado: "planejado"
resumo: "Quantos contratos estão sem correspondência no cadastro de órgãos?"
tags:
  - "projeto/conecta-bi"
  - "area/bi"
  - "tema/indicadores"
  - "tema/orgaos"
  - "tema/qualidade"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
aliases:
  - "IND-06"
  - "Quantos contratos estão sem correspondência no cadastro de órgãos?"
pergunta: "Quantos contratos estão sem correspondência no cadastro de órgãos?"
sprint: "[[Sprint 4 - Evolução e qualidade]]"
evidencias: []
---

# IND-06 - Contratos sem órgão correspondente

## Pergunta do enunciado

Quantos contratos estão sem correspondência no cadastro de órgãos? ^pergunta

## Especificação de trabalho

| Aspecto | Definição para refinamento |
| --- | --- |
| Unidade e grão | Quantidade de contratos distintos e detalhamento dos registros representados. |
| Lógica conceitual | Contar as identidades distintas da fato elegível onde sk_orgao = -1. Conferir a classificação diante dos códigos normalizados do cadastro. |
| Filtros e apresentação | Explicitar o período. Quando um filtro de órgão excluir a categoria sentinela, identificar o efeito na leitura do cartão. |
| Teste sugerido | Listar chaves sem correspondência antes da associação e comparar com a lista sentinela na Gold. Verificar que seus valores continuam em IND-01 no recorte geral. |
| Definições a confirmar | Campo físico ID do contrato, versão elegível e distinção entre código inválido, rejeição e ausência de correspondência. |

## Rastreabilidade

O enunciado formula a pergunta na página 4. O PBB a distribui no marco [[Sprint 4 - Evolução e qualidade]]. A expressão DAX executável e o resultado de conciliação serão registrados com o modelo real. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]] · [[product_backlog_building|Product Backlog Building]] · [[Matriz de reconciliação]]

[[Q-03 - Códigos e desempate do cadastro]] · [[IND-01 - Valor total contratado]] · [[Regras de integração e histórico]] · [[US-11 - Histórico e camada Gold]] · [[US-18 - Qualidade e órgãos sem correspondência]]
