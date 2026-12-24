---
id: "US-09"
tipo: "historia"
estado: "planejado"
resumo: "Criar DAG no Airflow orquestrando Ingestão (Raw/Bronze) → Transformação (dbt) com registro de métricas/erros"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/engenharia"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[product_backlog_building]]"
aliases:
  - "US-09"
sprint: "[[Sprint 2 - Ingestão e modelagem]]"
epico: "[[EP02 - Exploração e ingestão]]"
responsaveis:
  - "Engenharia de Dados"
insumos_sugeridos:
  - "[[US-07 - Extração para Raw]]"
  - "[[US-08 - Bronze idempotente]]"
evidencias:
  - "[[EV-AIRFLOW-01 - Validação da DAG Raw Bronze]]"
  - "[[EV-AIRFLOW-02 - Métricas por lote e logs de falha]]"
  - "[[EV-AIRFLOW-03 - Prontidão da execução até a Gold]]"
  - "[[EV-AIRFLOW-04 - Conta de serviço do scheduler no MinIO]]"
  - "[[EV-AIRFLOW-05 - Janela real Raw e Bronze no Airflow]]"
  - "[[EV-AIRFLOW-06 - dbt no Airflow e leitura versionada da Bronze]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-23"
ultimo_resumo: "Vinculou o ensaio do ambiente dbt e da leitura versionada da Bronze."
apoio_ia: "ChatGPT"
---

# US-09 - Orquestração no Airflow

## História do PBB

Criar DAG no Airflow orquestrando Ingestão (Raw/Bronze) $\rightarrow$ Transformação (`dbt`) com registro de métricas/erros

## Critério de aceite principal

Pipeline executável ponta a ponta via Airflow. ^aceite

**Responsável no PBB** · Engenheiro. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 2, US-09.

## Preparar a validação

O desenho do SCRUM-125 está em [[DEC-AIRFLOW-01 - Ordem e retomada da DAG de ingestão]].

Ordenar o MERGE da Bronze, o snapshot, a publicação da Silver e a construção da Gold. Simular uma falha entre etapas e confirmar a retomada do lote antes da próxima atualização das mesmas chaves. [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]

**Evidência sugerida** · Referência a uma execução da DAG, etapas, métricas e erros saneados.

Contexto técnico ou de negócio · [[Arquitetura e stack]] · [[Camadas e metadados de carga]] · [[Operação colaborativa e DataOps]]

Insumos sugeridos para o planejamento · [[US-07 - Extração para Raw]] · [[US-08 - Bronze idempotente]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
