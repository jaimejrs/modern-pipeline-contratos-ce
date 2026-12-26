---
id: "EV-DELTA-06"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-26"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Comparou os controles e tempos de escrita local e no MinIO sobre a Bronze v1."
apoio_ia: "ChatGPT"
resumo: "O ensaio no MinIO levou 14,437 s e preservou 636.943 versões abertas e R$ 110.822.959.240,69 elegíveis. A listagem final do prefixo de teste voltou vazia."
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
  - "Saída agregada de capacidade_historico_minio.py fornecida por Jaime em 26/12/2026."
  - "[[EV-DELTA-05 - Snapshot e escrita local em escala]]"
  - "[[EV-DELTA-04 - Retomada do snapshot dbt na Silver Delta]]"
  - "[[EV-BR-06 - População contratual da Bronze v1]]"
  - "[[EV-BR-09 - Capacidade de leitura e associação da Bronze]]"
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Matriz de reconciliação]]"
  - "[[product_backlog_building|PBB, Sprint 2, US-11]]"
---

# EV-DELTA-06 - Snapshot e escrita no MinIO em escala

## Execução

Em 26/12/2026, Jaime executou `capacidade_historico_minio.py` com `python - --minio` no serviço `airflow-scheduler`. Resultado agregado `HISTORICO_MINIO_CONCILIADO`. Mesmas versões da EV-DELTA-05 — dbt-core 1.12.8, dbt-duckdb 1.11.1, DuckDB 2.0.1, PyArrow 26.0.1 e deltalake 1.6.6.

Prefixo exclusivo de validação em `s3://lake-dev/_validacao/airflow-minio/escala-a992fc9c0f164447a1521656e5a40037/`. SHA-256 da cópia de referência do script avulso — `18893adea2ddb89f2c4639009841be34f024536efd4cd827c387621f128e16bb`. A saída não inclui hora, commit ou hash do arquivo executado.

## Recorte e método

O teste leu contratos da Bronze v1 e manteve as sete colunas da EV-DELTA-05. O dbt usou DuckDB local, chave `isn_sic` e estratégia `check`. A projeção inclui todos os instrumentos da origem para medir volume. A classificação da EV-BR-06 delimita o indicador de valor contratado.

O script exportou o histórico, gravou uma única tabela Delta v0 no MinIO, leu a versão explícita e comparou a projeção e o snapshot. Em seguida repetiu o build com a mesma entrada, exportou novamente e comparou com a v0, incluindo identificadores SCD e intervalos. A segunda passagem não chamou o escritor Delta.

| Controle | Esperado pela EV-DELTA-05 | MinIO | Diferença |
| --- | ---: | ---: | ---: |
| Linhas históricas | 636.943 | 636.943 | 0 |
| ISNs distintos | 636.943 | 636.943 | 0 |
| Versões abertas | 636.943 | 636.943 | 0 |
| Elegíveis | 199.791 | 199.791 | 0 |
| Valor contratado elegível (R$) | 110.822.959.240,69 | 110.822.959.240,69 | 0,00 |
| Candidato pendente | 1 | 1 | 0 |
| Tipo em revisão | 752 | 752 | 0 |
| Repetição idêntica | Sim | Sim | Nenhuma |

## Comparação com o disco local

| Etapa em segundos | Local | MinIO | MinIO menos local |
| --- | ---: | ---: | ---: |
| Projeção da Bronze v1 | 3,542 | 3,504 | −0,038 |
| Primeiro build dbt | 3,938 | 4,003 | +0,065 |
| Exportação | 0,310 | 0,311 | +0,001 |
| Escrita Delta | 0,306 | 0,337 | +0,031 |
| Releitura e conferência | 0,872 | 1,122 | +0,250 |
| Segundo build dbt | 3,664 | 3,669 | +0,005 |
| Nova exportação | 0,313 | 0,299 | −0,014 |
| Conferência da repetição | 1,011 | 1,068 | +0,057 |
| Total cronometrado | 13,968 | 14,437 | +0,469 |

No MinIO, as cinco primeiras etapas somaram 9,277 s. A repetição e suas verificações somaram 5,036 s. Outros 0,124 s ficaram fora dos blocos individuais. O total inclui preparação e limpeza do ensaio. A diferença observada de 3,36% compara uma execução por destino. A releitura inclui conexão, extensões e verificações. Os tempos não isolam o custo de rede.

| Recurso | Local | MinIO |
| --- | ---: | ---: |
| Arquivos de dados Delta | 1 | 1 |
| Tamanho da tabela com log (MiB) | 26,83 | 26,84 |
| Pico de RSS do processo principal (MiB) | 440,39 | 457,67 |
| Maior pico de RSS entre os filhos (MiB) | 1.072,63 | 1.036,77 |

Os picos são independentes e não representam o consumo simultâneo do contêiner. Depois das conferências, a limpeza condicionada aos objetos do ensaio retornou `prefixo_vazio`. Isso confirma a ausência de objetos visíveis na listagem. Não houve verificação de versões antigas ou marcadores de exclusão.

## Conclusão

O ensaio confirmou a gravação e a leitura no MinIO de desenvolvimento com o volume da Bronze e esquema reduzido. O prefixo definitivo da Silver, o projeto completo, a concorrência, a recuperação do estado e o aceite da US-11 continuam em aberto. Revisão humana pendente.

Próxima prova — em uma cópia de teste, aumentar em R$ 0,01 o valor de um único elegível. Aplicar o fechamento e a abertura em um único MERGE Delta. Exigir 636.944 linhas históricas, 636.943 versões abertas, 199.791 elegíveis, total corrente simulado de R$ 110.822.959.240,70 e leitura preservada da v0. Reaplicar a alteração e conferir se o histórico e o número da versão permanecem estáveis.
