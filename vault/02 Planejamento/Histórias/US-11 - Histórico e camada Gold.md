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
  - "[[EV-SILVER-03 - Precisão monetária no histórico Delta]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2027-01-01"
ultimo_resumo: "Vinculou a validação de quatro casas decimais no histórico Delta."
apoio_ia: "ChatGPT"
---

# US-11 - Histórico e camada Gold

## História do PBB

Implementar `dbt snapshots` (SCD Tipo 2) para alterações em contratos e construir camada Gold (`fct_contratos`, `dim_orgaos`, `dim_fornecedores`, `dim_tempo`)

## Critério de aceite principal

Contratos órfãos mapeados para `sk_orgao = -1` (`"Órgão Não Encontrado"`). ^aceite

**Responsável no PBB** · Analista de Dados. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 2, US-11.

## Preparar a validação

Validar a transferência do snapshot dbt para o histórico Delta. Provar fechamento e abertura de versões, retomada idempotente e construção da estrela com suas quatro versões identificadas. Conferir a retirada de instrumentos reclassificados sem perder o histórico. [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]

**Evidência sugerida** · Exemplo de alteração legítima, versão elegível e linha órfã ligada à dimensão de chave -1.

Contexto técnico ou de negócio · [[Modelo dimensional e linhagem]] · [[Regras de integração e histórico]] · [[Q-02 - Grão, chaves e versão da fato]] · [[IND-06 - Contratos sem órgão correspondente]]

Insumos sugeridos para o planejamento · [[US-05 - Grão e modelo dimensional]] · [[US-10 - Silver e cadastro de órgãos]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
