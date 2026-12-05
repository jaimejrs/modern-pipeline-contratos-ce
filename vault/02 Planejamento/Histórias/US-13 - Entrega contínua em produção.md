---
id: "US-13"
tipo: "historia"
estado: "planejado"
resumo: "Configurar Self-Hosted Runner no servidor Ubuntu e workflow CD (cd_deploy.yml) para deploy automático em lake-prod"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/engenharia"
fontes:
  - "[[product_backlog_building]]"
aliases:
  - "US-13"
sprint: "[[Sprint 3 - MVP do Power BI]]"
epico: "[[EP01 - Infraestrutura e DataOps]]"
responsaveis:
  - "Engenharia de Dados"
insumos_sugeridos:
  - "[[US-03 - Monorepo e CI]]"
  - "[[US-09 - Orquestração no Airflow]]"
  - "[[US-12 - Testes de qualidade dbt]]"
evidencias: []
---

# US-13 - Entrega contínua em produção

## História do PBB

Configurar Self-Hosted Runner no servidor Ubuntu e workflow CD (`cd_deploy.yml`) para deploy automático em `lake-prod`

## Critério de aceite principal

Merge na `main` atualiza produção e roda `dbt build --target prod`. ^aceite

**Responsável no PBB** · Engenheiro. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 3, US-13.

## Preparar a validação

**Evidência sugerida** · Registro do merge, versão implantada e resultado do build de produção no runner.

Contexto técnico ou de negócio · [[Operação colaborativa e DataOps]] · [[Q-06 - Buckets e prefixos por ambiente]]

Insumos sugeridos para o planejamento · [[US-03 - Monorepo e CI]] · [[US-09 - Orquestração no Airflow]] · [[US-12 - Testes de qualidade dbt]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
