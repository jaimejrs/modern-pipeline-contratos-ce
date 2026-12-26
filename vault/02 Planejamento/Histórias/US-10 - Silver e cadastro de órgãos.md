---
id: "US-10"
tipo: "historia"
estado: "planejado"
resumo: "Desenvolver camada Silver no dbt-duckdb: tipagem, LPAD para zeros à esquerda, deduplicação do cadastro S3 e quarentena de inválidos"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/dados"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[product_backlog_building]]"
aliases:
  - "US-10"
sprint: "[[Sprint 2 - Ingestão e modelagem]]"
epico: "[[EP03 - Modelagem e qualidade do DW]]"
responsaveis:
  - "Análise de Dados"
insumos_sugeridos:
  - "[[US-04 - Exploração da API e do S3]]"
  - "[[US-08 - Bronze idempotente]]"
evidencias:
  - "[[EV-BR-09 - Capacidade de leitura e associação da Bronze]]"
  - "[[EV-BR-08 - Diagnóstico dos vínculos e dos rateios]]"
  - "[[EV-BR-07 - Associação anual da Bronze e exceções]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Vinculou a medição da Bronze e manteve pendente a validação da saída Silver."
apoio_ia: "ChatGPT"
---

# US-10 - Silver e cadastro de órgãos

## História do PBB

Desenvolver camada Silver no `dbt-duckdb`: tipagem, `LPAD` para zeros à esquerda, deduplicação do cadastro S3 e quarentena de inválidos

## Critério de aceite principal

Zero multiplicação de contratos no join com órgãos. ^aceite

**Responsável no PBB** · Analista de Dados. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 2, US-10.

## Preparar a validação

[[EV-BR-09 - Capacidade de leitura e associação da Bronze]] reproduziu o controle de cardinalidade e valor em 3,579 s com pico de RSS de 1.067,21 MiB no processo. A saída Silver ainda precisa da mesma conferência.

[[EV-BR-07 - Associação anual da Bronze e exceções]] confirmou 199.791 ISNs e R$ 110.822.959.240,69 antes e depois dos vínculos na Bronze. Repetir o teste no dbt e na saída Silver. Separar 98.850 casos sem cobertura e 10.674 sem órgão no período coberto.

No mesmo recorte, reproduzir os 28 instrumentos cujo órgão existe apenas em outro ano e os 10.646 cujo código não consta do CSV. Conferir em separado os 35 vínculos divergentes com ambos os códigos encontrados. [[EV-BR-08 - Diagnóstico dos vínculos e dos rateios]]

Ler a Bronze por versão e validar a saída Silver Delta. Testar os dois vínculos anuais de [[DEC-MOD-01 - Modelo Silver e Gold]] com linhas, ISNs e soma antes e depois. Confrontar com [[EV-MOD-01 - Ensaio de associação e totais]]. [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]

**Evidência sugerida** · Tabela comparativa antes/depois da junção, duplicatas tratadas e motivos das rejeições.

Contexto técnico ou de negócio · [[Regras de integração e histórico]] · [[Q-03 - Códigos e desempate do cadastro]] · [[Dicionário e mapeamento origem-destino]]

Insumos sugeridos para o planejamento · [[US-04 - Exploração da API e do S3]] · [[US-08 - Bronze idempotente]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
