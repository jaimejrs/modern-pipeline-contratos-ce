---
id: "EV-DELTA-02"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-26"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Comparou a escrita e a leitura por versão no disco do scheduler e no MinIO de desenvolvimento."
apoio_ia: "ChatGPT"
resumo: "Dois ambientes reproduziram R$ 125,60 em v0, R$ 135,61 em v1 e R$ 125,60 na releitura de v0. A fato manteve dois instrumentos."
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
  - "Duas saídas agregadas de piloto_delta.py fornecidas por Jaime em 26/12/2026."
  - "[[EV-DELTA-01 - Ensaio local de versões Silver e Gold]]"
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[EV-AIRFLOW-04 - Conta de serviço do scheduler no MinIO]]"
  - "[[Matriz de reconciliação]]"
---

# EV-DELTA-02 - Escrita e leitura no scheduler e MinIO

## Execução

Jaime executou `piloto_delta.py` duas vezes no serviço `airflow-scheduler` em 26/12/2026. A primeira execução usou disco temporário do contêiner e a segunda usou a opção `--minio`. Ambas retornaram `PILOTO_DELTA_OK` com deltalake 1.6.6, PyArrow 26.0.1 e DuckDB 2.0.1. As saídas não informam a hora, o commit nem as versões mínimas do protocolo Delta.

O prefixo exclusivo do segundo teste foi `s3://lake-dev/_validacao/airflow-minio/piloto-4b849bfafbfd4c7a81f53e68f617746c/`. Os dados são fictícios. As tabelas de negócio ficaram fora do teste. O script de referência é o da EV-DELTA-01.

## Recorte e método

O Python de ingestão gravou com delta-rs o histórico de instrumentos, a fato e as dimensões de órgão, fornecedor e tempo. O Python do ambiente dbt usou DuckDB e `delta_scan` para ler versões explícitas. As três dimensões ficaram em v0. A versão consultada na tabela abaixo se aplica ao histórico e à fato.

O ensaio fixou duas chaves de negócio. Um instrumento mudou de R$ 100,10 para R$ 110,11 e o outro permaneceu com R$ 25,50 e órgão desconhecido. O script construiu os intervalos de histórico diretamente, verificou as versões abertas, as junções, os códigos com zeros iniciais e o tipo DECIMAL(18,2).

| Leitura | Histórico | Versões abertas | Fato | Sem órgão | Disco (R$) | MinIO (R$) | Diferença (R$) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v0 | 2 | 2 | 2 | 1 | 125,60 | 125,60 | 0,00 |
| v1 | 3 | 2 | 2 | 1 | 135,61 | 135,61 | 0,00 |
| v0 novamente | 2 | 2 | 2 | 1 | 125,60 | 125,60 | 0,00 |

As contagens foram idênticas nos dois ambientes. A correção aumentou o valor corrente em R$ 10,01 e acrescentou uma linha ao histórico. A consulta posterior da v0 recuperou o total original sem reverter a versão mais recente.

## Conclusão

O ensaio demonstra interoperabilidade de escrita e leitura versionada no servidor e no prefixo de teste do MinIO. Ainda faltam a execução de snapshots dbt, a retomada após falha, a publicação conjunta da estrela, os testes em escala e a reconciliação real com a [[EV-BR-06 - População contratual da Bronze v1|EV-BR-06]]. As permissões sobre os destinos definitivos da Silver e da Gold exigem verificação específica.

Para a próxima prova, interromper uma carga sintética entre dimensão e fato, ler as quatro tabelas pela publicação anterior, retomar e repetir a mesma entrada. Conferir versões, chaves, valores e órgão desconhecido em cada fase. Revisão humana pendente.
