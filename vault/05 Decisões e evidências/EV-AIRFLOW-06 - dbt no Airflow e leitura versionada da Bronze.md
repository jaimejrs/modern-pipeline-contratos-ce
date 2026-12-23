---
id: "EV-AIRFLOW-06"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-23"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-23"
ultimo_resumo: "Registrou o ensaio local de versões Delta e o bloqueio da validação no scheduler."
apoio_ia: "ChatGPT"
resumo: "Ambiente dbt/DuckDB no Airflow e leitura da Bronze com seleção explícita de versões."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-09 - Orquestração no Airflow]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "[SCRUM-128](https://mirlenyalves95.atlassian.net/browse/SCRUM-128)"
  - "[[EV-AIRFLOW-05 - Janela real Raw e Bronze no Airflow]]"
  - "[[EV-AIRFLOW-03 - Prontidão da execução até a Gold]]"
  - "[Extensão Delta do DuckDB](https://duckdb.org/docs/stable/core_extensions/delta)"
---

# EV-AIRFLOW-06 - dbt no Airflow e leitura versionada da Bronze

## Execução

Em 2026-12-23, a revisão `3da2694` acrescentou à imagem do Airflow 3.4.0 o dbt Core 1.12.8, dbt-duckdb 1.11.1 e DuckDB 2.0.1. As versões são as mesmas do piloto Silver e ficam em ambiente Python separado. As extensões oficiais `httpfs`, `aws` e `delta` são instaladas na construção da imagem. O código fica em [airflow/dbt](../../airflow/dbt).

## Recorte e método

O teste usa o adaptador dbt-duckdb e `delta_scan` com as versões fornecidas. O banco da conferência roda em memória. A autenticação usa a conta que o scheduler já recebe do MinIO. O comando retorna somente agregados de linhas, chaves, versão, observação e preservação de zeros.

| Ensaio local isolado | Esperado | Observado | Diferença |
| --- | --- | --- | --- |
| Contratos Delta v0 | 2 linhas e 2 chaves | 2 linhas e 2 chaves | 0 |
| Contratos Delta v1 | 3 linhas e 3 chaves | 3 linhas e 3 chaves | 0 |
| Unidades Delta v0 | 2 chaves e um código com zero inicial | 2 chaves e um código com zero inicial | 0 |
| Versão inexistente | Rejeitar o pedido | O comando retornou falha saneada | 0 sucessos indevidos |

A imagem final foi construída, executou o comando empacotado e passou no `pip check`. No teste isolado, a rede permitia somente o MinIO de teste. O comando de conferência usou as extensões já presentes na imagem.

## Conclusão

O ensaio local confirmou leitura de versões Delta, preservação de zeros e falha com versão inexistente. O ensaio direto no host terminou antes de comprovar a leitura real, com erro na etapa que carrega as extensões e consulta a Bronze. A imagem candidata, com extensões já empacotadas, está pronta para a conferência no contêiner. A leitura real no scheduler e sua instalação dependem da autorização interativa do Docker. A DAG permaneceu pausada e sem novos disparos nesta sessão.
