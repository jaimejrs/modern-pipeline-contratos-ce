---
id: "Q-05"
tipo: "questao"
estado: "aberto"
resumo: "Qual data de referência, janela de proximidade e regra de fronteira definem quais vigências aparecem?"
tags:
  - "projeto/conecta-bi"
  - "area/bi"
  - "tema/temporal"
  - "tema/decisao"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
  - "[[polotica_e_guia_de_uso_de_ia]]"
aliases:
  - "Q-05"
responsaveis:
  - "Análise de BI e Análise de Dados"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Relacionou o ensaio de 13/12 à proposta da US-05."
apoio_ia: "ChatGPT"
---

# Q-05 - Referência e janela de vencimento

## Pergunta a resolver

Qual data de referência, janela de proximidade e regra de fronteira definem quais vigências aparecem?

## O que os documentos estabelecem

O enunciado requer definição da referência e da janela. A história US-17 exige regra visível no painel. Não informa quantidade de dias.

## Proposta em revisão

A proposta usa o término vigente entre D e D+30, inclusive. O ensaio das seeds confirmou três casos na janela fictícia. Faltam as situações reais, as rescisões e a validação das bordas após alteração do término. [[DEC-MOD-01 - Modelo Silver e Gold]] · [[EV-MOD-01 - Ensaio de associação e totais]]

## Como fechar a questão

Simular contratações antes da referência, nos dois limites, após o limite e com fim ausente. Documentar unidade, inclusividade e tratamento de vencidos, ausentes e versões alteradas.

Papel sugerido para conduzir a validação · Análise de BI e Análise de Dados.

Para encerrar, use [[Modelo - Decisão técnica]], registre a decisão, a data, a justificativa e quem validou. Vincule o registro às notas afetadas.

## Fontes e itens afetados

[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf|Caso da mentoria]] · [[product_backlog_building|Product Backlog Building]] · [[polotica_e_guia_de_uso_de_ia|Política de uso de IA]] · [[IND-05 - Contratos próximos do vencimento]] · [[US-06 - Wireframe e regras temporais]] · [[US-17 - Contratos próximos do vencimento]]
