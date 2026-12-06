---
id: "US-02"
tipo: "historia"
estado: "planejado"
resumo: "Subir docker-compose.yml (MinIO + Airflow) e criar buckets lake-dev e lake-prod"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/engenharia"
fontes:
  - "[[product_backlog_building]]"
aliases:
  - "US-02"
sprint: "[[Sprint 1 - Base e exploração]]"
epico: "[[EP01 - Infraestrutura e DataOps]]"
responsaveis:
  - "Engenharia de Dados"
insumos_sugeridos:
  - "[[US-01 - Servidor e acesso da equipe]]"
evidencias:
  - "[[EV-INFRA-01 - MinIO no servidor]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-05"
ultimo_resumo: "Registrou evidência de acesso às interfaces MinIO e Airflow pelo Tailscale."
apoio_ia: "ChatGPT"
---

# US-02 - MinIO e Airflow

## História do PBB

Subir `docker-compose.yml` (MinIO + Airflow) e criar buckets `lake-dev` e `lake-prod`

## Critério de aceite principal

Console MinIO e UI Airflow acessíveis via Tailscale. ^aceite

**Responsável no PBB** · Engenheiro. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 1, US-02.

## Preparar a validação

**Evidência sugerida** · Registro de acesso às duas interfaces pela rede privada e identificação dos dois ambientes.

Contexto técnico ou de negócio · [[Operação colaborativa e DataOps]] · [[Camadas e metadados de carga]] · [[Q-06 - Buckets e prefixos por ambiente]]

Insumos sugeridos para o planejamento · [[US-01 - Servidor e acesso da equipe]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
