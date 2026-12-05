---
id: "EV-INFRA-01"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-05"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-05"
ultimo_resumo: "Registrou Airflow ativo e acesso à UI por Tailscale informado por Jaime."
apoio_ia: "ChatGPT"
resumo: "Evidência de MinIO, buckets e Airflow no servidor Ubuntu acessível via Tailscale."
tags:
  - "projeto/conecta-bi"
  - "tema/evidencia"
  - "area/engenharia"
historias:
  - "[[US-02 - MinIO e Airflow]]"
responsaveis:
  - "Engenharia de Dados"
fontes:
  - "[[product_backlog_building]]"
  - "[[infraestrutura_colaborativa_e_dataops]]"
---

# EV-INFRA-01 - MinIO no servidor

## Execução

Em 2026-12-05, Jaime informou a construção local da imagem `conecta-bi/minio:2025-10-15` a partir da tag comunitária `RELEASE.2025-10-15T17-29-55Z` e a inicialização por `docker compose up -d minio` no servidor Ubuntu. A saída saneada de `docker compose ps` indicou o contêiner `Up (healthy)` com as portas 9000 e 9001 vinculadas ao IP do Tailscale. A captura da interface mostrou `lake-dev` e `lake-prod`; `lake-dev` apareceu como `PRIVATE`. Não registrar credenciais ou IP particular no repositório público.

## Recorte e método

Critério da [[US-02 - MinIO e Airflow]]: console MinIO e UI Airflow acessíveis por Tailscale e buckets `lake-dev` e `lake-prod`. A captura comprova acesso ao console MinIO e presença dos dois buckets. A saída de `docker compose up airflow-init` terminou com código 0 após a migração do banco. A saída de `docker compose ps` mostrou `airflow-api-server`, `airflow-scheduler` e `airflow-dag-processor` como `Up`, PostgreSQL e MinIO como `healthy`, e a porta 8080 do Airflow vinculada apenas ao Tailscale. Jaime informou que conseguiu entrar na interface do Airflow pelo Windows. Foi solicitado um comando para ativar e consultar o versionamento de `lake-prod`; a saída da consulta ainda não foi anexada.

| Cenário | Esperado | Observado | Interpretação |
| --- | --- | --- | --- |
| MinIO | Contêiner saudável | `Up (healthy)` informado | Evidência parcial de execução |
| Buckets | `lake-dev`, `lake-prod` | Ambos aparecem na interface | Nomes confirmados visualmente |
| Acesso privado | Sem acesso anônimo | `lake-dev`: `PRIVATE` | Confirmar também em `lake-prod` |
| Airflow | UI por Tailscale | Inicialização concluída, serviços `Up`, acesso confirmado por Jaime | Critério principal observado |

## Conclusão

O critério principal da US-02 foi observado. Ainda faltam a confirmação de privacidade de `lake-prod` e a saída `Status: Enabled` do versionamento para registrar essas opções adicionais. Revisão humana formal do aceite pendente.
