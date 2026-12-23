---
id: "EV-AIRFLOW-04"
tipo: "evidencia"
estado: "aprovado"
criado_em: "2026-12-23"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-23"
ultimo_resumo: "Registrou o aceite de DE - Jaime à validação do acesso do scheduler ao lake-dev."
apoio_ia: "ChatGPT"
resumo: "Prova de acesso restrito do scheduler ao MinIO com leitura e escrita isoladas."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
historias:
  - "[[US-09 - Orquestração no Airflow]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "[SCRUM-128](https://mirlenyalves95.atlassian.net/browse/SCRUM-128)"
  - "[[EV-AIRFLOW-03 - Prontidão da execução até a Gold]]"
  - "[[Q-06 - Buckets e prefixos por ambiente]]"
  - "[Controle de acesso no MinIO](https://github.com/minio/docs/blob/main/source/administration/identity-access-management/policy-based-access-control.rst)"
---

# EV-AIRFLOW-04 - Conta de serviço do scheduler no MinIO

## Execução

Em 2026-12-23, com o Airflow na revisão `dd94451`, foi emitida no MinIO uma chave de acesso dedicada ao scheduler, com a política de sessão versionada em [airflow/minio-lake-dev-policy.json](../../airflow/minio-lake-dev-policy.json). A política limita o acesso ao bucket `lake-dev` e limita operações sobre objetos a `raw/`, `bronze/contratos/`, `bronze/unidades/` e `_validacao/airflow-minio/`. A permissão de exclusão de objetos se aplica somente ao prefixo de validação.

As credenciais foram armazenadas no `.env` local do servidor com modo 0600. Somente o serviço do scheduler foi recriado para carregar a configuração. Antes da recriação, a DAG estava pausada e não havia execuções em andamento no Airflow.

## Recorte e método

A prova executou diretamente dentro do contêiner do scheduler, usando os mesmos clientes e variáveis de ambiente da ingestão. A escrita usou um subprefixo novo em `_validacao/airflow-minio/` e objetos sintéticos. O teste de `lake-prod` fez somente uma consulta de autorização do bucket.

| Cenário | Esperado | Observado | Diferença |
| --- | --- | --- | --- |
| Acesso autenticado a `lake-dev` | Consultar o bucket do Airflow | `HeadBucket` passou com a identidade de serviço | 0 falhas |
| Leitura da Bronze existente | Abrir as duas versões Delta por meio do cliente do scheduler | `bronze/contratos` e `bronze/unidades` abertas em Delta v0 | 0 alterações |
| Objeto sintético no prefixo isolado | Gravar e reler o mesmo conteúdo pelo cliente S3 | `PutObject` condicional e `GetObject` passaram | 0 divergências |
| Delta sintética no prefixo isolado | Gravar e reler duas linhas pelo cliente Delta | Tabela v0 com 2 linhas conferidas | 0 divergências |
| Limite do bucket | Recusar acesso a `lake-prod` | `HeadBucket` retornou HTTP 403 | 0 acessos indevidos |
| Estado do Airflow | Manter a DAG pausada e a contagem de disparos | `raw_bronze_lake_dev` pausada, com 0 disparos antes e depois | 0 disparos |
| Limpeza do teste | Remover apenas os objetos criados e confirmar o subprefixo vazio | Objetos sintéticos removidos e a listagem do subprefixo voltou vazia | 0 resíduos visíveis |

## Conclusão

O acesso do scheduler ao `lake-dev` foi confirmado para o fluxo Raw e Bronze. A prova isolada fecha o bloqueio de autenticação registrado na EV-AIRFLOW-03. A execução real do SCRUM-128 ainda depende da Silver, da Gold e do encadeamento dbt no Airflow.

## Aceite

Em 2026-12-23, DE - Jaime (Jaime Teixeira) aprovou explicitamente nesta conversa a validação da conta de serviço do scheduler, sua restrição ao lake-dev e a prova isolada de leitura e escrita.
