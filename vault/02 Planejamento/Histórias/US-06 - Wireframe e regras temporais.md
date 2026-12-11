---
id: "US-06"
tipo: "historia"
estado: "planejado"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-11"
ultimo_resumo: "Vinculou seeds da Gold sintética para prototipagem; wireframe e PBIP seguem pendentes."
apoio_ia: "ChatGPT"
resumo: "Mapear as 6 perguntas de negócio, definir regras de data (evolução e vigência) e criar wireframe + Gold mockada (dbt seed)"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/bi"
  - "area/dados"
fontes:
  - "[[product_backlog_building]]"
aliases:
  - "US-06"
sprint: "[[Sprint 1 - Base e exploração]]"
epico: "[[EP04 - Inteligência de negócio]]"
responsaveis:
  - "Análise de BI"
  - "Análise de Dados"
insumos_sugeridos:
  - "[[US-04 - Exploração da API e do S3]]"
  - "[[US-05 - Grão e modelo dimensional]]"
evidencias:
  - "[[DEC-US06-MOCK-01 - Contrato da Gold sintética]]"
---

# US-06 - Wireframe e regras temporais

## História do PBB

Mapear as 6 perguntas de negócio, definir regras de data (evolução e vigência) e criar wireframe + Gold mockada (`dbt seed`)

## Critério de aceite principal

Wireframe validado e projeto `.pbip` inicial versionado no Git. ^aceite

**Responsável no PBB** · Analista de BI + Dados. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 1, US-06.

## Preparar a validação

**Evidência sugerida** · Wireframe ligado às seis perguntas, revisão dos papéis, Gold sintética identificada e referência ao PBIP inicial.

Contexto técnico ou de negócio · [[Catálogo das seis perguntas]] · [[Q-04 - Data da evolução temporal]] · [[Q-05 - Referência e janela de vencimento]]

Insumos sugeridos para o planejamento · [[US-04 - Exploração da API e do S3]] · [[US-05 - Grão e modelo dimensional]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].

## Insumo de Engenharia para o protótipo

As quatro seeds fictícias e os resultados esperados estão descritos em [transform/README.md](../../../transform/README.md) e [[DEC-US06-MOCK-01 - Contrato da Gold sintética]]. O wireframe e o PBIP dependem do trabalho de BI; esta entrega isolada não encerra a US-06. As regras definitivas seguem Q-02 a Q-05.
