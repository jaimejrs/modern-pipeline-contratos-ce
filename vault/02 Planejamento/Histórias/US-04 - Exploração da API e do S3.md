---
id: "US-04"
tipo: "historia"
estado: "planejado"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-11"
ultimo_resumo: "Vinculou o escopo das fontes e a decisão operacional proposta; modelagem permanece em aberto."
apoio_ia: "ChatGPT"
resumo: "Explorar API do Ceará Transparente (paginação, filtros, limites) e bucket S3 (estrutura de órgãos)"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/engenharia"
  - "area/dados"
fontes:
  - "[[product_backlog_building]]"
aliases:
  - "US-04"
sprint: "[[Sprint 1 - Base e exploração]]"
epico: "[[EP02 - Exploração e ingestão]]"
responsaveis:
  - "Engenharia de Dados"
  - "Análise de Dados"
insumos_sugeridos: []
evidencias:
  - "[[EV-API-01]]"
  - "[[EV-S3-01 - Perfil do cadastro de unidades gestoras]]"
  - "[[DEC-FONTES-01 - Escopo operacional das fontes]]"
---

# US-04 - Exploração da API e do S3

## História do PBB

Explorar API do Ceará Transparente (paginação, filtros, limites) e bucket S3 (estrutura de órgãos)

## Critério de aceite principal

Documento `docs/escopo_fontes.md` com endpoint, bucket, período e limitações. ^aceite

**Responsável no PBB** · Engenheiro + Dados. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 1, US-04.

## Preparar a validação

**Evidência sugerida** · Ficha de fontes com identificadores, paginação, bucket/caminho, período, frequência e limitações acordados, sem credenciais.

Contexto técnico ou de negócio · [[Fonte - Contratos do Ceará Transparente]] · [[Fonte - Cadastro de órgãos no S3]] · [[Q-01 - Escopo e acesso às fontes]]

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].

## Evidência da Fonte 1

**Observado na amostra.** Em 04/12/2026, 15 consultas de dados cobriram três janelas multipágina. A análise de 600 registros está em [[EV-API-01]]. O resumo de ingestão está em [[Fonte - Contratos do Ceará Transparente]].

**Em aberto.** O acesso ao objeto público e a estrutura do CSV foram observados em [[EV-S3-01 - Perfil do cadastro de unidades gestoras]]. A regra de associação ainda precisa explicar 54 pares divergentes em 200 contratos da amostra. O recorte operacional consta em [[DEC-FONTES-01 - Escopo operacional das fontes]] e no [documento de escopo](../../../docs/escopo_fontes.md), pendente de revisão interna da equipe. A cadência do provedor permanece desconhecida.

**Teste ou decisão.** Confrontar códigos candidatos com o cadastro, registrar cobertura e duplicatas e revisar internamente o recorte proposto. A execução integral do período e a regra definitiva de associação ainda dependem de testes e decisões específicas. [[Fonte - Cadastro de órgãos no S3]] · [[Q-01 - Escopo e acesso às fontes]] · [[EV-API-01#Conclusão]]

## Evidência da Fonte 2

Em 06/12/2026, Jaime observou 5.023 linhas do CSV de unidades gestoras (2022–2026). `codigo` tem seis caracteres e não se repete dentro do ano; `codigoorgao` tem oito caracteres e se repete entre unidades. Na amostra de 200 contratos de novembro de 2026, 200 `cod_gestora` aparecem em `codigo` do cadastro 2026, mas apenas 146 pares `(cod_gestora, cod_orgao)` coincidem com `(codigo, codigoorgao)`. A causa dos 54 desencontros e a regra de join continuam abertas. [[EV-S3-01 - Perfil do cadastro de unidades gestoras]] · [[Q-03 - Códigos e desempate do cadastro]]
