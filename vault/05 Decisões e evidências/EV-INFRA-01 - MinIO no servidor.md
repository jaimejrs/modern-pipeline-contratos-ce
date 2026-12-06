---
id: "EV-INFRA-01"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-05"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-06"
ultimo_resumo: "Registrou ambos os buckets privados e versionamento habilitado em lake-prod."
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

Critério da [[US-02 - MinIO e Airflow]]: console MinIO e UI Airflow acessíveis por Tailscale e buckets `lake-dev` e `lake-prod`. A captura comprova acesso ao console MinIO e presença dos dois buckets. A saída de `docker compose up airflow-init` terminou com código 0 após a migração do banco. A saída de `docker compose ps` mostrou `airflow-api-server`, `airflow-scheduler` e `airflow-dag-processor` como `Up`, PostgreSQL e MinIO como `healthy`, e a porta 8080 do Airflow vinculada apenas ao Tailscale. Jaime informou que conseguiu entrar na interface do Airflow pelo Windows. Em 06/12/2026, Jaime informou que ambos os buckets apareciam como `PRIVATE` no console. A consulta `mc version info conecta/lake-prod` retornou `versioning is enabled`; nenhuma credencial foi registrada nesta nota.

| Cenário | Esperado | Observado | Interpretação |
| --- | --- | --- | --- |
| MinIO | Contêiner saudável | `Up (healthy)` informado | Evidência parcial de execução |
| Buckets | `lake-dev`, `lake-prod` | Ambos aparecem na interface | Nomes confirmados visualmente |
| Acesso privado | Sem acesso anônimo | `lake-dev` e `lake-prod`: `PRIVATE` (relato de Jaime) | Confirmar por revisão humana do console |
| Versionamento de `lake-prod` | Ativado | `mc version info`: `enabled` (saída informada por Jaime) | Estado consultado via API S3 |
| Airflow | UI por Tailscale | Inicialização concluída, serviços `Up`, acesso confirmado por Jaime | Critério principal observado |

## Conclusão

O critério principal da US-02 foi observado; Jaime também informou que ambos os buckets estão privados e mostrou a resposta de versionamento habilitado de `lake-prod`. Revisão humana formal do aceite ainda pendente.
