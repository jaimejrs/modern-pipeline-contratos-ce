---
id: "US-12"
tipo: "historia"
estado: "planejado"
resumo: "Configurar dbt tests (unique, not_null, relationships) e teste warn para monitoramento de órfãos"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/dados"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[product_backlog_building]]"
aliases:
  - "US-12"
sprint: "[[Sprint 2 - Ingestão e modelagem]]"
epico: "[[EP03 - Modelagem e qualidade do DW]]"
responsaveis:
  - "Análise de Dados"
insumos_sugeridos:
  - "[[US-10 - Silver e cadastro de órgãos]]"
  - "[[US-11 - Histórico e camada Gold]]"
evidencias: []
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Detalhou a validação da US-12 para a arquitetura Delta."
apoio_ia: "ChatGPT"
---

# US-12 - Testes de qualidade dbt

## História do PBB

Configurar `dbt tests` (`unique`, `not_null`, `relationships`) e teste `warn` para monitoramento de órfãos

## Critério de aceite principal

`dbt build` passa sem erros críticos nos dados reais. ^aceite

**Responsável no PBB** · Analista de Dados. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 2, US-12.

## Preparar a validação

Executar os testes também sobre as versões Delta candidatas. Conferir unicidade, intervalos históricos, sentinelas, chaves e somas. Falha crítica impede a troca da publicação ativa. [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]

**Evidência sugerida** · Resultado do dbt build com testes críticos e monitor de órfãos identificados separadamente.

Contexto técnico ou de negócio · [[Matriz de reconciliação]] · [[Regras de integração e histórico]]

Insumos sugeridos para o planejamento · [[US-10 - Silver e cadastro de órgãos]] · [[US-11 - Histórico e camada Gold]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
