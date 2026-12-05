---
id: "SPR-01"
tipo: "sprint"
estado: "planejado"
resumo: "Ambiente colaborativo operacional no servidor Ubuntu, fontes de dados mapeadas e contratos de dados/modelagem acordados entre os 3 papéis."
tags:
  - "projeto/conecta-bi"
  - "area/gestao"
  - "tema/sprint"
fontes:
  - "[[product_backlog_building]]"
  - "[[cronograma_do_projeto]]"
aliases:
  - "Sprint 1"
inicio: "2026-12-09"
fim: "2026-12-18"
---

# Sprint 1 - Base e exploração

**Janela planejada** · 09/12/2026 a 18/12/2026.

## Meta do PBB

Ambiente colaborativo operacional no servidor Ubuntu, fontes de dados mapeadas e contratos de dados/modelagem acordados entre os 3 papéis. ^meta

## Histórias e responsáveis

| História | Épico | Responsável no PBB |
| --- | --- | --- |
| [[US-01 - Servidor e acesso da equipe]] | [[EP01 - Infraestrutura e DataOps]] | Engenheiro |
| [[US-02 - MinIO e Airflow]] | [[EP01 - Infraestrutura e DataOps]] | Engenheiro |
| [[US-03 - Monorepo e CI]] | [[EP01 - Infraestrutura e DataOps]] | Engenheiro |
| [[US-04 - Exploração da API e do S3]] | [[EP02 - Exploração e ingestão]] | Engenheiro + Dados |
| [[US-05 - Grão e modelo dimensional]] | [[EP03 - Modelagem e qualidade do DW]] | Analista de Dados |
| [[US-06 - Wireframe e regras temporais]] | [[EP04 - Inteligência de negócio]] | Analista de BI + Dados |

## Preparar a review

Validar acesso dos três papéis, mostrar as fontes e levar à equipe um diagrama, um contrato de dados e um wireframe.

[[Q-01 - Escopo e acesso às fontes]] · [[Q-02 - Grão, chaves e versão da fato]] · [[Q-03 - Códigos e desempate do cadastro]] · [[Q-04 - Data da evolução temporal]] · [[Q-05 - Referência e janela de vencimento]] · [[Q-06 - Buckets e prefixos por ambiente]]

Use [[Modelo - Review e retrospectiva]] para registrar o que foi demonstrado. Datas em [[cronograma_do_projeto|Cronograma original]], meta e aceites em [[product_backlog_building|Product Backlog Building]], §3.
