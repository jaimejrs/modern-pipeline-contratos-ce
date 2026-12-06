---
id: "BACK"
tipo: "mapa"
estado: "documentado"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-06"
ultimo_resumo: "Vinculou a convenção proposta de commits e títulos de PR ao fluxo de trabalho."
apoio_ia: "ChatGPT"
resumo: "Índice de cinco épicos, 24 histórias e cinco sprints com o fluxo de aceite."
tags:
  - "projeto/conecta-bi"
  - "area/gestao"
  - "tema/backlog"
fontes:
  - "[[product_backlog_building]]"
  - "[[cronograma_do_projeto]]"
---

# Backlog e fluxo no Jira

O PBB é a referência de escopo e aceite. Para consultar por sprint, papel ou épico, abra [[Painel do projeto.base|Painel do projeto]]. O quadro operacional previsto é o Jira. Antes de commitar ou abrir PR, consulte [[Padrão de commits e PRs]].

## Épicos

- [[EP01 - Infraestrutura e DataOps]] · Ambiente Ubuntu, rede privada, Docker, monorepo e entrega contínua.
- [[EP02 - Exploração e ingestão]] · Explorar as fontes, extrair com dlt e estabelecer Raw e Bronze idempotente.
- [[EP03 - Modelagem e qualidade do DW]] · Tipar, deduplicar, preservar histórico e entregar dimensões e fato conciliáveis.
- [[EP04 - Inteligência de negócio]] · Conectar a Gold, construir o modelo semântico e responder às seis perguntas do caso.
- [[EP05 - Validação e entrega]] · Demonstrar reexecução, conciliação, documentação e reprodutibilidade.

## Histórias por sprint

| Sprint | Histórias previstas |
| --- | --- |
| [[Sprint 1 - Base e exploração]] | [[US-01 - Servidor e acesso da equipe]] · [[US-02 - MinIO e Airflow]] · [[US-03 - Monorepo e CI]] · [[US-04 - Exploração da API e do S3]] · [[US-05 - Grão e modelo dimensional]] · [[US-06 - Wireframe e regras temporais]] |
| [[Sprint 2 - Ingestão e modelagem]] | [[US-07 - Extração para Raw]] · [[US-08 - Bronze idempotente]] · [[US-09 - Orquestração no Airflow]] · [[US-10 - Silver e cadastro de órgãos]] · [[US-11 - Histórico e camada Gold]] · [[US-12 - Testes de qualidade dbt]] |
| [[Sprint 3 - MVP do Power BI]] | [[US-13 - Entrega contínua em produção]] · [[US-14 - Conexão oficial do Power BI]] · [[US-15 - Medidas e painel do MVP]] · [[US-16 - Primeira conciliação]] |
| [[Sprint 4 - Evolução e qualidade]] | [[US-17 - Contratos próximos do vencimento]] · [[US-18 - Qualidade e órgãos sem correspondência]] · [[US-19 - Filtros e navegação do painel]] · [[US-20 - Teste de reexecução e alteração]] |
| [[Sprint 5 - Documentação e entrega]] | [[US-21 - Catálogo e linhagem dbt]] · [[US-22 - Catálogo de indicadores e conciliação]] · [[US-23 - README e reprodutibilidade]] · [[US-24 - Release e backup da Gold]] |

## Fluxo do Jira

Backlog → Selected for Sprint → In Progress → In Review (PR) → Validation (QA) → Done.

O PBB lista as labels eng-dados, ana-dados, ana-bi, mvp, dataops e qualidade. As tags e propriedades do vault servem para recuperar contexto. Registre a chave ou o link da issue quando existir e sincronize os estados que a equipe efetivamente verificar.

## Condições para Done

1. PR aprovado por pelo menos um colega e integrado à main.
2. CI aprovado com ruff, SQLFluff, gitleaks e dbt parse.
3. Critérios de aceite verificados por evidência, como log saneado, consulta de conciliação ou teste dbt.
4. Documentação correspondente atualizada, como schema.yml, ADR ou catálogo de indicadores.

As fichas reproduzem a história, o responsável e o critério principal do PBB. A seção de evidência e os insumos sugeridos orientam a equipe a verificar o aceite. Uma evidência sugerida ainda precisa de execução. [[product_backlog_building|Product Backlog Building]] §4 · [[Registro de decisões e evidências]]
