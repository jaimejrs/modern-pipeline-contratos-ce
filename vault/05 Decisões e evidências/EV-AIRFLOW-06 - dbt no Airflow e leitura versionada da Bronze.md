---
id: "EV-AIRFLOW-06"
tipo: "evidencia"
estado: "aprovado"
criado_em: "2026-12-23"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-23"
ultimo_resumo: "Registrou o aceite de DE - Jaime à instalação do dbt/DuckDB e à leitura da Bronze real."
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

## Conferência no servidor

Em 2026-12-23, a imagem `conecta-bi/airflow:dbt-bronze-3da2694` foi construída a partir da revisão integrada `c3a75b5` com o ambiente dbt da revisão `3da2694`. A primeira conferência rodou em um contêiner temporário na rede do Airflow, com a conta de serviço do scheduler. Após a conciliação, apenas o scheduler foi recriado e a leitura foi repetida no serviço ativo.

| Tabela e versão no lake-dev | Linhas | Chaves distintas | Diferença para a referência |
| --- | ---: | ---: | ---: |
| `bronze/contratos` v0 | 636.943 | 636.943 | 0 |
| `bronze/contratos` v1 | 636.943 | 636.943 | 0 |
| `bronze/unidades` v0 | 5.023 | 5.023 | 0 |

As contagens correspondem às de [[EV-AIRFLOW-05 - Janela real Raw e Bronze no Airflow]]. A v1 de contratos tem observação máxima mais recente que a v0, confirmando a leitura da versão solicitada mesmo com contagens iguais. Unidades v0 apresentou 101 linhas com código iniciado por zero. A conferência no scheduler ativo reproduziu as contagens e os agregados do contêiner temporário para contratos v1 e unidades v0.

## Conclusão

O scheduler ativo confirmou dbt Core 1.12.8, dbt-duckdb 1.11.1 e DuckDB 2.0.1. Scheduler, processador de DAGs e banco de metadados responderam saudáveis. A DAG `raw_bronze_lake_dev` permaneceu pausada e com uma única execução registrada antes e depois da atualização. A conferência leu a Bronze sem gravar no MinIO. A leitura versionada está disponível para a integração com a Silver.

## Aceite

Em 2026-12-23, DE - Jaime (Jaime Teixeira) aprovou explicitamente nesta conversa a instalação do dbt/DuckDB no scheduler do Airflow e a validação da leitura versionada das tabelas Bronze Delta reais no lake-dev. O aceite cobre a preparação do ambiente e a conciliação registrada nesta evidência.
