---
id: "EV-DELTA-04"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-26"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Registrou a retomada a partir do DuckDB e a repetição idempotente no disco e no MinIO."
apoio_ia: "ChatGPT"
resumo: "No disco e no MinIO, o histórico do dbt foi recuperado do DuckDB e gravado em Delta após interrupção. A repetição manteve três versões históricas e duas abertas."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-11 - Histórico e camada Gold]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "Duas saídas agregadas de piloto_snapshot_delta.py fornecidas por Jaime em 26/12/2026."
  - "[[EV-DELTA-03 - Falha e retomada da publicação da Gold]]"
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[EV-AIRFLOW-04 - Conta de serviço do scheduler no MinIO]]"
  - "[[Matriz de reconciliação]]"
  - "[[product_backlog_building|PBB, Sprint 2, US-11]]"
---

# EV-DELTA-04 - Retomada do snapshot dbt na Silver Delta

## Execução

Em 26/12/2026, Jaime executou `piloto_snapshot_delta.py` no serviço `airflow-scheduler`, primeiro em disco temporário e depois com `--minio`. As duas saídas agregadas indicam `SNAPSHOT_DELTA_OK` com dbt-core 1.12.8, dbt-duckdb 1.11.1, DuckDB 2.0.1, PyArrow 26.0.1 e deltalake 1.6.6. O segundo ensaio gravou o histórico em `s3://lake-dev/_validacao/airflow-minio/snapshot-ed3dd18e5ea34b7da47df009bba6648c/historico/`.

SHA-256 da cópia de referência do script avulso — `1f006033a1023b2422974ebacc3dbcce9c29f55a1a59031748a7fae639662ec2`. As saídas não registram hash do arquivo executado, hora ou commit do servidor.

## Recorte e método

O projeto dbt reduzido usou dois ISNs fictícios. O snapshot em DuckDB adotou `unique_key: isn_sic`, estratégia `check` sobre código do órgão e valor contratado, com `hard_deletes: ignore`. Só o valor do primeiro instrumento mudou de R$ 100,10 para R$ 110,11. O segundo permaneceu em R$ 25,50. Os totais consideram apenas as versões abertas.

1. O primeiro build gerou duas versões abertas. A exportação local em Parquet alimentou o Delta v0 com PyArrow e delta-rs.
2. Depois do segundo build, o subprocesso do dbt terminou com código programado 73 antes da exportação. O controlador conferiu que o Delta ainda continha o corte inicial.
3. O controlador removeu o CSV fictício e o Parquet intermediário do ensaio. Outro processo reabriu o DuckDB em leitura, exportou o histórico sem repetir o build e permitiu gravar v1. O teste conferiu os identificadores SCD, o início da versão original, o fechamento coincidente com a abertura seguinte e o instrumento inalterado.
4. O terceiro build repetiu o lote corrigido. A comparação do histórico completo evitou uma gravação redundante. O controlador releu a v0 e conferiu a igualdade com o estado inicial.

| Controle | Esperado | Disco | MinIO | Diferença |
| --- | ---: | ---: | ---: | ---: |
| Versões Delta após carga, interrupção, retomada e repetição | 0 → 0 → 1 → 1 | 0 → 0 → 1 → 1 | 0 → 0 → 1 → 1 | Nenhuma |
| Total corrente após interrupção (R$) | 125,60 | 125,60 | 125,60 | 0,00 |
| Total corrente após retomada (R$) | 135,61 | 135,61 | 135,61 | 0,00 |
| Linhas no histórico final | 3 | 3 | 3 | 0 |
| Versões abertas | 2 | 2 | 2 | 0 |
| Intervalos contíguos no ISN alterado | Sim | Sim | Sim | Nenhuma |
| Repetição sem versão adicional | Sim | Sim | Sim | Nenhuma |
| v0 preservada | Sim | Sim | Sim | Nenhuma |

## Conclusão

A retomada recuperou o estado persistido do snapshot entre processos, com acréscimo de R$ 10,01 no total corrente. As três linhas SCD2 representam dois instrumentos. Os números 0 e 1 identificam commits da tabela Delta. A repetição foi idempotente porque o script conferiu o conteúdo antes de escrever.

O controlador permaneceu em execução e o arquivo DuckDB ficou em pasta temporária local, inclusive no modo MinIO. O teste não cobre perda desse arquivo, reinício do contêiner, retentativa de DAG, carga incremental em escala ou o projeto dbt completo. A sobrescrita integral ficou restrita à tabela sintética. Esta evidência isolada não conclui a US-11 nem autoriza publicação em produção. Revisão humana pendente.

A próxima medição usa a Bronze de contratos v1 e unidades v0 em leitura. Cronometrar a tipagem e as junções anuais, medir memória e conferir os controles das [[EV-BR-06 - População contratual da Bronze v1]] e [[EV-BR-08 - Diagnóstico dos vínculos e dos rateios]]. Medir o custo do snapshot e da escrita Delta separadamente, conforme a [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]].
