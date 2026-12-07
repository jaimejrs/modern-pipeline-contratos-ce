---
id: "US-07"
tipo: "historia"
estado: "planejado"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-07"
ultimo_resumo: "Vinculou evidência dos dois lotes do piloto Raw em lake-dev, sem alterar o aceite da história."
apoio_ia: "ChatGPT"
resumo: "Implementar extração dlt da API e S3 gravando 1:1 na camada Raw (Parquet comprimido) com tratamento de erros/retries"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/engenharia"
fontes:
  - "[[product_backlog_building]]"
aliases:
  - "US-07"
sprint: "[[Sprint 2 - Ingestão e modelagem]]"
epico: "[[EP02 - Exploração e ingestão]]"
responsaveis:
  - "Engenharia de Dados"
insumos_sugeridos:
  - "[[US-02 - MinIO e Airflow]]"
  - "[[US-04 - Exploração da API e do S3]]"
evidencias:
  - "[[DEC-US07-RAW-01 - Proposta de ingestão para Raw]]"
  - "[[EV-RAW-01 - Execução do piloto de ingestão Raw]]"
---

# US-07 - Extração para Raw

## História do PBB

Implementar extração `dlt` da API e S3 gravando 1:1 na camada Raw (Parquet comprimido) com tratamento de erros/retries

## Critério de aceite principal

Carga completa do período acordado no MinIO com metadados. ^aceite

**Responsável no PBB** · Engenheiro. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 2, US-07.

## Preparar a validação

**Evidência sugerida** · Identificação do lote de cada fonte, período coberto, contagem e localização lógica da saída Raw.

Contexto técnico ou de negócio · [[Fonte - Contratos do Ceará Transparente]] · [[Fonte - Cadastro de órgãos no S3]] · [[Camadas e metadados de carga]]

Insumos sugeridos para o planejamento · [[US-02 - MinIO e Airflow]] · [[US-04 - Exploração da API e do S3]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].

## Desenho proposto em revisão

[[DEC-US07-RAW-01 - Proposta de ingestão para Raw]] define leitura paginada da API, captura do CSV externo, lotes imutáveis, manifesto, retomada e ensaios de falha. O período, a frequência e o caminho físico dependem da US-04, Q-01 e Q-06. Esta proposta não comprova execução nem altera o estado planejado desta história.

## Piloto executado em desenvolvimento

Em 07/12/2026, Jaime executou no `lake-dev` a janela de novembro de 2026 da API (2.721 linhas, 28 páginas) e o CSV público de unidades gestoras (5.023 linhas). Ambos os manifestos foram confirmados como `complete`, com contagens iguais nos arquivos Parquet. Evidência: [[EV-RAW-01 - Execução do piloto de ingestão Raw]]. O período oficial e os ensaios pendentes permanecem necessários para o critério de aceite principal.
