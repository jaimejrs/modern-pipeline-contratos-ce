---
id: "Q-04"
tipo: "questao"
estado: "aberto"
resumo: "Qual campo representa a contratação e qual periodicidade orienta a série?"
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
  - "Q-04"
responsaveis:
  - "Análise de BI e Análise de Dados"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Relacionou o ensaio de 13/12 à proposta da US-05."
apoio_ia: "ChatGPT"
---

# Q-04 - Data da evolução temporal

## Pergunta a resolver

Qual campo representa a contratação e qual periodicidade orienta a série?

## O que os documentos estabelecem

O caso exige documentar a data. A história US-06 pede regras de data. Os documentos não fixam um campo físico.

## Proposta em revisão

Usar o mês de assinatura é a proposta para o MVP. Em três de 362 instrumentos elegíveis, o mês de início diferiu do mês de assinatura. Validar a interpretação e os totais mensais com BI. [[DEC-MOD-01 - Modelo Silver e Gold]] · [[EV-MOD-01 - Ensaio de associação e totais]]

## Como fechar a questão

Listar datas disponíveis no esquema, comparar o mesmo contrato quando as datas caem em meses diferentes, e validar a interpretação com o público. Registrar campo, nulos, intervalo e reflexos nos filtros.

Papel sugerido para conduzir a validação · Análise de BI e Análise de Dados.

Para encerrar, use [[Modelo - Decisão técnica]], registre a decisão, a data, a justificativa e quem validou. Vincule o registro às notas afetadas.

## Fontes e itens afetados

[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf|Caso da mentoria]] · [[product_backlog_building|Product Backlog Building]] · [[polotica_e_guia_de_uso_de_ia|Política de uso de IA]] · [[IND-01 - Valor total contratado]] · [[IND-04 - Evolução temporal]] · [[US-06 - Wireframe e regras temporais]] · [[US-15 - Medidas e painel do MVP]]
