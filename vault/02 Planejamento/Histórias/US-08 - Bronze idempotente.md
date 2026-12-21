---
id: "US-08"
tipo: "historia"
estado: "planejado"
resumo: "Construir camada Bronze em Delta Table com MERGE (Upsert) idempotente e logs de carga (_loaded_at, _batch_id)"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/engenharia"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[product_backlog_building]]"
aliases:
  - "US-08"
sprint: "[[Sprint 2 - Ingestão e modelagem]]"
epico: "[[EP02 - Exploração e ingestão]]"
responsaveis:
  - "Engenharia de Dados"
insumos_sugeridos:
  - "[[US-05 - Grão e modelo dimensional]]"
  - "[[US-07 - Extração para Raw]]"
evidencias:
  - "[[EV-BR-01 - Inicialização Bronze com a Raw conciliada]]"
  - "[[EV-BR-02 - Auditoria dos manifestos Raw na Bronze]]"
  - "[[EV-BR-03 - MERGE e proteção contra lotes antigos]]"
  - "[[EV-BR-04 - Ensaio de reexecução do MERGE no lake-dev]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-20"
ultimo_resumo: "Vinculou o ensaio de repetição e alteração do MERGE no lake-dev."
apoio_ia: "ChatGPT"
---

# US-08 - Bronze idempotente

## História do PBB

Construir camada Bronze em Delta Table com `MERGE` (Upsert) idempotente e logs de carga (`_loaded_at`, `_batch_id`)

## Critério de aceite principal

Reexecução da carga não duplica registros na Bronze. ^aceite

**Responsável no PBB** · Engenheiro. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 2, US-08.

## Preparar a validação

Consumir somente manifestos Raw completos. Registrar as versões Delta antes e depois do MERGE, conferir idempotência e garantir que o lote possa ser retomado pela Silver. [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]

**Evidência sugerida** · Mesmo lote representado antes e depois da reexecução, com contagens e totais comparáveis.

Contexto técnico ou de negócio · [[Camadas e metadados de carga]] · [[Regras de integração e histórico]] · [[Ensaio sintético de carga]]

Insumos sugeridos para o planejamento · [[US-05 - Grão e modelo dimensional]] · [[US-07 - Extração para Raw]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
