---
id: "US-04"
tipo: "historia"
estado: "planejado"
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

**Em aberto.** A US-04 permanece planejada. Falta validar acesso, estrutura e chave do cadastro no S3 e acordar com a mentoria o período, a frequência e as limitações das duas fontes.

**Teste ou decisão.** Confrontar os códigos candidatos com o cadastro, registrar cobertura e duplicatas e levar o recorte à mentoria. Entregar `docs/escopo_fontes.md` com os dois acessos e a decisão registrada. [[Fonte - Cadastro de órgãos no S3]] · [[Q-01 - Escopo e acesso às fontes]] · [[EV-API-01#Conclusão]]
