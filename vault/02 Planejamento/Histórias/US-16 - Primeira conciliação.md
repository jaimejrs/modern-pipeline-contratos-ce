---
id: "US-16"
tipo: "historia"
estado: "planejado"
resumo: "Executar primeira rodada de reconciliação (Bronze $\\times$ Gold $\\times$ Power BI) para o mesmo recorte temporal"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/dados"
  - "area/bi"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[product_backlog_building]]"
aliases:
  - "US-16"
sprint: "[[Sprint 3 - MVP do Power BI]]"
epico: "[[EP05 - Validação e entrega]]"
responsaveis:
  - "Análise de Dados"
  - "Análise de BI"
insumos_sugeridos:
  - "[[US-12 - Testes de qualidade dbt]]"
  - "[[US-14 - Conexão oficial do Power BI]]"
  - "[[US-15 - Medidas e painel do MVP]]"
evidencias: []
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Detalhou a validação da US-16 para a arquitetura Delta."
apoio_ia: "ChatGPT"
---

# US-16 - Primeira conciliação

## História do PBB

Executar primeira rodada de reconciliação (Bronze $\times$ Gold $\times$ Power BI) para o mesmo recorte temporal

## Critério de aceite principal

Contagens e somas batem 100% entre SQL no DW e cartões no BI. ^aceite

**Responsável no PBB** · Analista de Dados + BI. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 3, US-16.

## Preparar a validação

Registrar o ID da publicação, as versões Delta usadas na consulta SQL e a atualização correspondente do Power BI. Comparar conjuntos de ISNs e centavos, inclusive para órfãos. [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]

**Evidência sugerida** · Consultas e cartões do mesmo recorte com contagem e soma coincidentes.

Contexto técnico ou de negócio · [[Matriz de reconciliação]] · [[Ensaio sintético de carga]]

Insumos sugeridos para o planejamento · [[US-12 - Testes de qualidade dbt]] · [[US-14 - Conexão oficial do Power BI]] · [[US-15 - Medidas e painel do MVP]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
