---
id: "US-01"
tipo: "historia"
estado: "planejado"
resumo: "Provisionar servidor Ubuntu (8GB), Tailscale, usuários SSH e acesso via VS Code Remote-SSH"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/engenharia"
fontes:
  - "[[product_backlog_building]]"
aliases:
  - "US-01"
sprint: "[[Sprint 1 - Base e exploração]]"
epico: "[[EP01 - Infraestrutura e DataOps]]"
responsaveis:
  - "Engenharia de Dados"
insumos_sugeridos: []
evidencias: []
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-05"
ultimo_resumo: "Vinculou tutorial de Tailscale, SSH e VS Code para a equipe."
apoio_ia: "ChatGPT"
---

# US-01 - Servidor e acesso da equipe

## Guia de acesso

[Tutorial de Tailscale, SSH e VS Code](../../../docs/acesso-servidor-tailscale-vscode.md) para Jaime, Renan e Felipe. O acesso de Renan e Felipe ainda depende das chaves públicas e do compartilhamento da máquina no Tailscale; não há evidência dos três logins concluídos.

## História do PBB

Provisionar servidor Ubuntu (8GB), Tailscale, usuários SSH e acesso via VS Code Remote-SSH

## Critério de aceite principal

Os 3 integrantes conectam via SSH com usuários isolados. ^aceite

**Responsável no PBB** · Engenheiro. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 1, US-01.

## Preparar a validação

**Evidência sugerida** · Registro saneado de um acesso de cada um dos três papéis, identificando somente o papel e o ambiente.

Contexto técnico ou de negócio · [[Operação colaborativa e DataOps]] · [[CTX-01 - Engenharia e operação]]

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
