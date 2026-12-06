---
id: "US-03"
tipo: "historia"
estado: "planejado"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-06"
ultimo_resumo: "Vinculou o guia proposto e o check de mensagens de commits e PRs."
apoio_ia: "ChatGPT"
resumo: "Estruturar monorepo no GitHub, .env.example, proteção da main e CI inicial (ruff, sqlfluff, gitleaks)"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/engenharia"
fontes:
  - "[[product_backlog_building]]"
aliases:
  - "US-03"
sprint: "[[Sprint 1 - Base e exploração]]"
epico: "[[EP01 - Infraestrutura e DataOps]]"
responsaveis:
  - "Engenharia de Dados"
insumos_sugeridos:
  - "[[US-01 - Servidor e acesso da equipe]]"
evidencias: []
---

# US-03 - Monorepo e CI

## História do PBB

Estruturar monorepo no GitHub, `.env.example`, proteção da `main` e CI inicial (`ruff`, `sqlfluff`, `gitleaks`)

## Critério de aceite principal

PR de teste bloqueado se falhar lint ou conter segredo. ^aceite

**Responsável no PBB** · Engenheiro. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 1, US-03.

## Preparar a validação

**Evidência sugerida** · PR de ensaio com o resultado de lint e verificação de segredos. Para o teste use exclusivamente um marcador sintético apropriado.

Contexto técnico ou de negócio · [[Operação colaborativa e DataOps]] · [[AGENTS]]

Insumos sugeridos para o planejamento · [[US-01 - Servidor e acesso da equipe]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].

## Convenção de commits

O guia [[Padrão de commits e PRs]] propõe o formato `tipo(escopo): descrição`. O workflow `ci_commits.yml` verifica mensagens de commits novos e título em PRs para `main`. A criação e a execução do check não encerram o aceite principal desta história, que ainda pede ensaio de bloqueio de lint e de segredos com evidência própria.
