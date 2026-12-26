---
id: "EV-DELTA-07"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-26"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Registrou o MERGE SCD2, a reaplicação e o espaço ocupado pelas duas versões no MinIO."
apoio_ia: "ChatGPT"
resumo: "Uma correção simulada de R$ 0,01 fechou uma versão e abriu outra em um único commit Delta. A reaplicação preservou a v1 e as 636.943 versões abertas."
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
  - "Saída agregada de incremental_silver.py fornecida por Jaime em 26/12/2026."
  - "[[EV-DELTA-06 - Snapshot e escrita no MinIO em escala]]"
  - "[[EV-DELTA-05 - Snapshot e escrita local em escala]]"
  - "[[EV-DELTA-04 - Retomada do snapshot dbt na Silver Delta]]"
  - "[[EV-BR-06 - População contratual da Bronze v1]]"
  - "[[EV-BR-09 - Capacidade de leitura e associação da Bronze]]"
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Matriz de reconciliação]]"
  - "[[product_backlog_building|PBB, Sprint 2, US-11]]"
---

# EV-DELTA-07 - MERGE incremental e reaplicação na Silver

## Execução

Em 26/12/2026, Jaime executou `incremental_silver.py` com `python - --minio` no serviço `airflow-scheduler`. A saída agregada registra `INCREMENTAL_SILVER_OK`, dbt-core 1.12.8, dbt-duckdb 1.11.1, DuckDB 2.0.1, PyArrow 26.0.1 e deltalake 1.6.6.

Prefixo de teste em `s3://lake-dev/_validacao/airflow-minio/incremental-71b0c699a3e14ee584360df72fbffb98/`. SHA-256 da cópia de referência do script avulso — `4cf7b26da6c3873085506c925666a6d5593250c8309f362ac33a9f0b5bc692e9`. A saída não informa horário, commit ou hash do arquivo executado.

## Recorte e método

A Bronze de contratos v1 forneceu a mesma projeção de sete colunas da EV-DELTA-06. A correção de R$ 0,01 foi fictícia e ocorreu na cópia temporária de um único ISN elegível. A Bronze ficou intacta. As versões Delta v0 e v1 citadas abaixo pertencem à tabela de teste.

1. O primeiro snapshot gerou uma versão aberta por ISN. A gravação inicial e a releitura da v0 reproduziram a referência da EV-BR-06, inclusive um candidato pendente e 752 registros com tipo em revisão.
2. Após a correção local, o segundo build do dbt gerou o histórico ajustado. A comparação integral dos snapshots isolou a linha anterior com fim preenchido e a nova linha aberta do mesmo instrumento. O fim da anterior coincidiu com o início da nova.
3. Em um único MERGE, a correspondência por `isn_sic` e `dbt_scd_id` permitiu atualizar apenas o fim da versão aberta anterior e inserir a nova versão. O script reaplicou as mesmas duas linhas e releu a v0 e a v1, comparando cada uma com o respectivo snapshot.
4. Somente as linhas abertas classificadas como elegíveis entraram no total corrente. Os totais do teste ajustado não substituem a referência financeira da Bronze.

| Controle | Esperado | Observado | Diferença |
| --- | ---: | ---: | ---: |
| Atualizações, inserções e exclusões no MERGE | 1 / 1 / 0 | 1 / 1 / 0 | 0 |
| Atualizações, inserções e exclusões ao reaplicar | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| Versões Delta após carga, correção e reaplicação | 0 → 1 → 1 | 0 → 1 → 1 | Nenhuma |
| Histórico após ajuste | 636.944 | 636.944 | 0 |
| ISNs distintos com versão aberta | 636.943 | 636.943 | 0 |
| Versões abertas | 636.943 | 636.943 | 0 |
| Elegíveis correntes | 199.791 | 199.791 | 0 |
| Valor contratado elegível original (R$) | 110.822.959.240,69 | 110.822.959.240,69 | 0,00 |
| Valor simulado após ajuste (R$) | 110.822.959.240,70 | 110.822.959.240,70 | 0,00 |
| Intervalos contíguos e v0 preservada | Sim | Sim | Nenhuma |

## Tempo e armazenamento

| Etapa | Segundos |
| --- | ---: |
| Projeção da Bronze | 3,531 |
| Primeiro build dbt | 3,922 |
| Exportação inicial | 0,303 |
| Escrita no MinIO | 0,347 |
| Releitura inicial | 1,082 |
| Ajuste na cópia local | 0,271 |
| Segundo build dbt | 3,704 |
| Exportação ajustada | 0,295 |
| Comparação dos snapshots | 1,208 |
| MERGE SCD2 | 0,435 |
| Reaplicação | 0,141 |
| Verificação de v0 e v1 | 1,930 |
| Total cronometrado | 17,310 |

O tempo total inclui 0,141 s fora dos blocos individuais. Pico de RSS do processo principal de 646,54 MiB e maior pico entre os filhos de 1.069,59 MiB. Os picos não medem consumo simultâneo.

A v0 tinha um arquivo de dados. O conjunto de objetos visíveis no prefixo passou de 26,83 MiB para 54,18 MiB com as duas versões, acréscimo de 27,35 MiB. Isso é compatível com a reescrita do arquivo afetado e a retenção da versão anterior. A medição não representa o tamanho lógico da v1 isolada nem uma taxa fixa de crescimento por contrato. Ao final, a listagem do prefixo retornou vazia. O teste não examinou versões antigas dos objetos no bucket.

## Conclusão

O ensaio demonstrou fechamento e abertura atômicos e reaplicação idempotente do mesmo par em uma tabela Delta de teste. A escrita foi incremental. A identificação da alteração ainda comparou duas exportações completas. O cenário não cobre lotes fora de ordem, escritores concorrentes, reclassificação, recuperação do estado do dbt ou o modelo completo. Revisão humana pendente.

Para a US-11, automatizar a regressão com dados sintéticos e integrar a persistência ao snapshot do projeto. Medir arquivos reescritos e espaço retido em vários lotes antes de decidir particionamento, compactação ou retenção. Preservar as versões necessárias à recuperação e à publicação da Gold conforme a DEC-DELTA-01.
