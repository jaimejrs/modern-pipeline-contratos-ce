---
id: "SPR-02"
tipo: "sprint"
estado: "planejado"
resumo: "Dados reais da API e do S3 fluindo automaticamente até a camada Gold com idempotência, tratamento de histórico e testes de qualidade ativos."
tags:
  - "projeto/conecta-bi"
  - "area/gestao"
  - "tema/sprint"
fontes:
  - "[[product_backlog_building]]"
  - "[[cronograma_do_projeto]]"
aliases:
  - "Sprint 2"
inicio: "2026-12-21"
fim: "2027-01-08"
---

# Sprint 2 - Ingestão e modelagem

**Janela planejada** · 21/12/2026 a 08/01/2027.

## Meta do PBB

Dados reais da API e do S3 fluindo automaticamente até a camada Gold com idempotência, tratamento de histórico e testes de qualidade ativos. ^meta

## Histórias e responsáveis

| História | Épico | Responsável no PBB |
| --- | --- | --- |
| [[US-07 - Extração para Raw]] | [[EP02 - Exploração e ingestão]] | Engenheiro |
| [[US-08 - Bronze idempotente]] | [[EP02 - Exploração e ingestão]] | Engenheiro |
| [[US-09 - Orquestração no Airflow]] | [[EP02 - Exploração e ingestão]] | Engenheiro |
| [[US-10 - Silver e cadastro de órgãos]] | [[EP03 - Modelagem e qualidade do DW]] | Analista de Dados |
| [[US-11 - Histórico e camada Gold]] | [[EP03 - Modelagem e qualidade do DW]] | Analista de Dados |
| [[US-12 - Testes de qualidade dbt]] | [[EP03 - Modelagem e qualidade do DW]] | Analista de Dados |

## Preparar a review

Seguir um lote desde ambas as fontes até a Gold, verificar zeros à esquerda, órfãos, versões e testes.

[[Regras de integração e histórico]] · [[Camadas e metadados de carga]] · [[Matriz de reconciliação]]

Use [[Modelo - Review e retrospectiva]] para registrar o que foi demonstrado. Datas em [[cronograma_do_projeto|Cronograma original]], meta e aceites em [[product_backlog_building|Product Backlog Building]], §3.
