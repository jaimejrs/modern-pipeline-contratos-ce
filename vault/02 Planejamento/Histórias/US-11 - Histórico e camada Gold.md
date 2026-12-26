---
id: "US-11"
tipo: "historia"
estado: "planejado"
resumo: "Implementar dbt snapshots (SCD Tipo 2) para alterações em contratos e construir camada Gold (fct_contratos, dim_orgaos, dim_fornecedores, dim_tempo)"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/dados"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[product_backlog_building]]"
aliases:
  - "US-11"
sprint: "[[Sprint 2 - Ingestão e modelagem]]"
epico: "[[EP03 - Modelagem e qualidade do DW]]"
responsaveis:
  - "Análise de Dados"
insumos_sugeridos:
  - "[[US-05 - Grão e modelo dimensional]]"
  - "[[US-10 - Silver e cadastro de órgãos]]"
evidencias:
  - "[[EV-DELTA-07 - MERGE incremental e reaplicação na Silver]]"
  - "[[EV-DELTA-06 - Snapshot e escrita no MinIO em escala]]"
  - "[[EV-DELTA-05 - Snapshot e escrita local em escala]]"
  - "[[EV-DELTA-04 - Retomada do snapshot dbt na Silver Delta]]"
  - "[[EV-DELTA-03 - Falha e retomada da publicação da Gold]]"
  - "[[EV-DELTA-02 - Escrita e leitura no scheduler e MinIO]]"
  - "[[EV-BR-06 - População contratual da Bronze v1]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Vinculou o MERGE incremental em escala e separou o ensaio da implementação definitiva."
apoio_ia: "ChatGPT"
---

# US-11 - Histórico e camada Gold

## História do PBB

Implementar `dbt snapshots` (SCD Tipo 2) para alterações em contratos e construir camada Gold (`fct_contratos`, `dim_orgaos`, `dim_fornecedores`, `dim_tempo`)

## Critério de aceite principal

Contratos órfãos mapeados para `sk_orgao = -1` (`"Órgão Não Encontrado"`). ^aceite

**Responsável no PBB** · Analista de Dados. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 2, US-11.

## Preparar a validação

Para o mesmo corte e as mesmas regras da [[EV-BR-06 - População contratual da Bronze v1]], comparar a fato com os 199.791 ISNs elegíveis e R$ 110.822.959.240,69. Revisar as pendências do perfil antes do aceite.

O piloto em [[EV-DELTA-02 - Escrita e leitura no scheduler e MinIO]] conferiu a escrita e a leitura de tabelas sintéticas. A [[EV-DELTA-03 - Falha e retomada da publicação da Gold]] preservou a publicação anterior durante uma interrupção simulada. A [[EV-DELTA-04 - Retomada do snapshot dbt na Silver Delta]] demonstrou a transferência e a retomada em projeto dbt reduzido e com dados sintéticos.

A [[EV-DELTA-05 - Snapshot e escrita local em escala]] mostrou que dois builds sobre a mesma projeção da Bronze v1 produziram o mesmo histórico de 636.943 ISNs. O ensaio incluiu uma escrita Delta local. A [[EV-DELTA-06 - Snapshot e escrita no MinIO em escala]] repetiu a prova no MinIO e manteve a v0, com uma gravação e duas conferências.

A [[EV-DELTA-07 - MERGE incremental e reaplicação na Silver]] testou uma correção isolada, o fechamento e a abertura no mesmo commit e a reaplicação sem novo commit. A referência de negócio permanece R$ 110.822.959.240,69.

Validar a transferência com o projeto completo, estado persistente recuperável e lotes reais. Automatizar o teste de regressão do MERGE, validar retomada e lotes fora de ordem e construir a estrela com suas quatro versões identificadas. Conferir a retirada de instrumentos reclassificados sem perder o histórico. [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]

**Evidência sugerida** · Exemplo de alteração legítima, versão elegível e linha órfã ligada à dimensão de chave -1.

Contexto técnico ou de negócio · [[Modelo dimensional e linhagem]] · [[Regras de integração e histórico]] · [[Q-02 - Grão, chaves e versão da fato]] · [[IND-06 - Contratos sem órgão correspondente]]

Insumos sugeridos para o planejamento · [[US-05 - Grão e modelo dimensional]] · [[US-10 - Silver e cadastro de órgãos]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
