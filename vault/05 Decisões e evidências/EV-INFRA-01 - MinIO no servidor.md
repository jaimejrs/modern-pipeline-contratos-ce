---
id: "EV-INFRA-01"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-05"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-05"
ultimo_resumo: "Registrou inicialização do MinIO e criação dos buckets; Airflow ainda pendente."
apoio_ia: "ChatGPT"
resumo: "Evidência parcial da US-02 no servidor Ubuntu acessível via Tailscale."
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

Critério da [[US-02 - MinIO e Airflow]]: console MinIO e UI Airflow acessíveis por Tailscale e buckets `lake-dev` e `lake-prod`. A captura comprova acesso ao console MinIO e presença dos dois buckets. Foi solicitado um comando para ativar e consultar o versionamento de `lake-prod`; a saída da consulta ainda não foi anexada. O Compose de Airflow está em preparação e ainda não foi executado no servidor.

| Cenário | Esperado | Observado | Interpretação |
| --- | --- | --- | --- |
| MinIO | Contêiner saudável | `Up (healthy)` informado | Evidência parcial de execução |
| Buckets | `lake-dev`, `lake-prod` | Ambos aparecem na interface | Nomes confirmados visualmente |
| Acesso privado | Sem acesso anônimo | `lake-dev`: `PRIVATE` | Confirmar também em `lake-prod` |
| Airflow | UI por Tailscale | Pendente | Aceite da US-02 ainda não concluído |

## Conclusão

Registro parcial, aguardando teste do Airflow, confirmação de privacidade de `lake-prod` e saída `Status: Enabled` do versionamento. Revisão humana do aceite pendente.
