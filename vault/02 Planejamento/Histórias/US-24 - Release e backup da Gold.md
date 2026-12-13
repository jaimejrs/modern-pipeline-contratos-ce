---
id: "US-24"
tipo: "historia"
estado: "planejado"
resumo: "Congelamento de versão (release v1.0), auditoria final de segurança (zero credenciais no Git) e backup da base Gold"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/engenharia"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[product_backlog_building]]"
aliases:
  - "US-24"
sprint: "[[Sprint 5 - Documentação e entrega]]"
epico: "[[EP01 - Infraestrutura e DataOps]]"
responsaveis:
  - "Engenharia de Dados"
insumos_sugeridos:
  - "[[US-13 - Entrega contínua em produção]]"
  - "[[US-20 - Teste de reexecução e alteração]]"
  - "[[US-23 - README e reprodutibilidade]]"
evidencias: []
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Detalhou a validação da US-24 para a arquitetura Delta."
apoio_ia: "ChatGPT"
---

# US-24 - Release e backup da Gold

## História do PBB

Congelamento de versão (`release v1.0`), auditoria final de segurança (zero credenciais no Git) e backup da base Gold

## Critério de aceite principal

Tag `v1.0` publicada na `main` com CI/CD verde. ^aceite

**Responsável no PBB** · Engenheiro. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 5, US-24.

## Preparar a validação

Preservar o manifesto ativo, os logs, checkpoints e arquivos de dados necessários às versões protegidas. Restaurar em prefixo isolado, ler com o protocolo Delta e comparar chaves e valores das quatro tabelas antes de registrar o resultado. [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]

**Evidência sugerida** · Tag da release, referência de backup sem segredos e resultados finais de CI/CD e auditoria de credenciais.

Contexto técnico ou de negócio · [[Operação colaborativa e DataOps]] · [[Entrega final e avaliação]]

Insumos sugeridos para o planejamento · [[US-13 - Entrega contínua em produção]] · [[US-20 - Teste de reexecução e alteração]] · [[US-23 - README e reprodutibilidade]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
