---
id: "US-10"
tipo: "historia"
estado: "planejado"
resumo: "Desenvolver camada Silver no dbt-duckdb: tipagem, LPAD para zeros à esquerda, deduplicação do cadastro S3 e quarentena de inválidos"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/dados"
fontes:
  - "[[product_backlog_building]]"
aliases:
  - "US-10"
sprint: "[[Sprint 2 - Ingestão e modelagem]]"
epico: "[[EP03 - Modelagem e qualidade do DW]]"
responsaveis:
  - "Análise de Dados"
insumos_sugeridos:
  - "[[US-04 - Exploração da API e do S3]]"
  - "[[US-08 - Bronze idempotente]]"
evidencias: []
---

# US-10 - Silver e cadastro de órgãos

## História do PBB

Desenvolver camada Silver no `dbt-duckdb`: tipagem, `LPAD` para zeros à esquerda, deduplicação do cadastro S3 e quarentena de inválidos

## Critério de aceite principal

Zero multiplicação de contratos no join com órgãos. ^aceite

**Responsável no PBB** · Analista de Dados. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 2, US-10.

## Preparar a validação

**Evidência sugerida** · Tabela comparativa antes/depois da junção, duplicatas tratadas e motivos das rejeições.

Contexto técnico ou de negócio · [[Regras de integração e histórico]] · [[Q-03 - Códigos e desempate do cadastro]] · [[Dicionário e mapeamento origem-destino]]

Insumos sugeridos para o planejamento · [[US-04 - Exploração da API e do S3]] · [[US-08 - Bronze idempotente]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
