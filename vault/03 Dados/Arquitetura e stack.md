---
id: "ARQ"
tipo: "arquitetura"
estado: "documentado"
resumo: "Desenho proposto das duas fontes até o Power BI, com os papéis da stack."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "area/dados"
  - "tema/medalhao"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[infraestrutura_colaborativa_e_dataops]]"
  - "[[product_backlog_building]]"
---

# Arquitetura e stack

Abra [[Mapa de linhagem.canvas|Mapa de linhagem]] para seguir visualmente as duas origens, a modelagem e a verificação dos resultados.

## Trajeto de uma carga

O Airflow orquestra a ingestão das duas fontes. O dlt extrai os registros. O MinIO guarda as camadas. A Bronze consolida chaves via Delta Lake. O dbt com DuckDB transforma os dados em Silver e Gold. O Power BI consome o modelo dimensional. [[arquitetura_e_stack_tecnologica|Arquitetura e stack]] · [[Camadas e metadados de carga]]

| Componente | Responsabilidade no desenho |
| --- | --- |
| API do Ceará Transparente / Amazon S3 | Contratos / cadastro externo de órgãos. O MinIO é o armazenamento interno do projeto. [[Fonte - Contratos do Ceará Transparente]] · [[Fonte - Cadastro de órgãos no S3]] |
| dlt + Airflow | Paginar e registrar estado de ingestão, orquestrar dependências, retentativas e logs de execução. |
| MinIO + Parquet | Preservar as extrações Raw por data e desacoplar armazenamento e processamento. |
| Delta Lake (`delta-rs`) | Controlar esquema e histórico transacional da Bronze, com `MERGE` por chave. |
| DuckDB + dbt-duckdb | Ler dados via extensões previstas `httpfs` e `delta`, tipar, modelar, testar e documentar transformações. |
| dbt Docs / Power BI | Publicar linhagem e dicionário / responder às seis perguntas sobre a Gold. |

## Limites da primeira entrega

O desenho prevê um servidor Ubuntu com 8 GB de RAM. A política de IA orienta priorizar processamento incremental ou em fluxo e DuckDB para volumes que não cabem confortavelmente em memória. Valide lotes e concorrência no ambiente real. [[infraestrutura_colaborativa_e_dataops|Infraestrutura e DataOps]] · [[polotica_e_guia_de_uso_de_ia|Política de uso de IA]]

Spark ou PySpark é uma evolução condicionada ao limite de um nó. Trino atende um possível cenário de consumo concorrente e federado. OpenMetadata ou DataHub são opções quando crescer a necessidade de catálogo. Esses itens pertencem ao roadmap futuro da arquitetura. [[arquitetura_e_stack_tecnologica|Arquitetura e stack]]

Os caminhos físicos variam entre os dois guias. Registre a convenção operacional em [[Q-06 - Buckets e prefixos por ambiente]].
