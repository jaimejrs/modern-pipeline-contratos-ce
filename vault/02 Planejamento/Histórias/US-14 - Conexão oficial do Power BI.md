---
id: "US-14"
tipo: "historia"
estado: "planejado"
resumo: "Configurar conexão oficial entre camada Gold (MinIO/DuckDB via Tailscale) e Power BI Desktop (.pbip)"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/bi"
  - "area/engenharia"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[product_backlog_building]]"
aliases:
  - "US-14"
sprint: "[[Sprint 3 - MVP do Power BI]]"
epico: "[[EP04 - Inteligência de negócio]]"
responsaveis:
  - "Análise de BI"
  - "Engenharia de Dados"
insumos_sugeridos:
  - "[[US-11 - Histórico e camada Gold]]"
  - "[[US-13 - Entrega contínua em produção]]"
evidencias: []
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Detalhou a validação da US-14 para a arquitetura Delta."
apoio_ia: "ChatGPT"
---

# US-14 - Conexão oficial do Power BI

## História do PBB

Configurar conexão oficial entre camada Gold (MinIO/DuckDB via Tailscale) e Power BI Desktop (`.pbip`)

## Critério de aceite principal

Atualização dos dados no Power BI sem intervenção manual em arquivos. ^aceite

**Responsável no PBB** · Analista de BI + Engenheiro. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 3, US-14.

## Preparar a validação

Demonstrar um refresh com um único identificador de publicação. Usar acesso SQL compatível com Delta ou extração automatizada da mesma publicação. Descartar leitura por curinga dos arquivos internos de cada tabela. [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]

**Evidência sugerida** · Registro de atualização a partir da Gold oficial e identificação da versão de dados consultada.

Contexto técnico ou de negócio · [[Q-07 - Consumo da Gold e formatos do Power BI]] · [[Modelo dimensional e linhagem]]

Insumos sugeridos para o planejamento · [[US-11 - Histórico e camada Gold]] · [[US-13 - Entrega contínua em produção]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
