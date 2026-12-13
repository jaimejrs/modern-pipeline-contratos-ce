---
id: "US-20"
tipo: "historia"
estado: "planejado"
resumo: "Executar bateria formal de testes de idempotência (reexecução dupla) e cenários de alteração de contrato"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/engenharia"
  - "area/dados"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[product_backlog_building]]"
aliases:
  - "US-20"
sprint: "[[Sprint 4 - Evolução e qualidade]]"
epico: "[[EP05 - Validação e entrega]]"
responsaveis:
  - "Engenharia de Dados"
  - "Análise de Dados"
insumos_sugeridos:
  - "[[US-08 - Bronze idempotente]]"
  - "[[US-11 - Histórico e camada Gold]]"
  - "[[US-12 - Testes de qualidade dbt]]"
evidencias: []
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Detalhou a validação da US-20 para a arquitetura Delta."
apoio_ia: "ChatGPT"
---

# US-20 - Teste de reexecução e alteração

## História do PBB

Executar bateria formal de testes de idempotência (reexecução dupla) e cenários de alteração de contrato

## Critério de aceite principal

Evidências salvas (logs Airflow + queries antes/depois) comprovando ausência de duplicação. ^aceite

**Responsável no PBB** · Engenheiro + Dados. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 4, US-20.

## Preparar a validação

Simular uma falha entre o snapshot e a Silver Delta e outra entre dimensões e fato. Confirmar recuperação sem versões extras, sem alteração no painel durante a falha e com o efeito correto após a retomada. [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]

**Evidência sugerida** · Lotes e resultados antes/depois dos dois cenários, com logs saneados e consultas reproduzíveis.

Contexto técnico ou de negócio · [[Ensaio sintético de carga]] · [[Matriz de reconciliação]] · [[Regras de integração e histórico]]

Insumos sugeridos para o planejamento · [[US-08 - Bronze idempotente]] · [[US-11 - Histórico e camada Gold]] · [[US-12 - Testes de qualidade dbt]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
