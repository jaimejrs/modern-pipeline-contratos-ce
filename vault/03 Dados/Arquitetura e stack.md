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
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[infraestrutura_colaborativa_e_dataops]]"
  - "[[product_backlog_building]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Atualizou o fluxo até o BI e os papéis de dbt, DuckDB e delta-rs."
apoio_ia: "ChatGPT"
---

# Arquitetura e stack

Abra [[Mapa de linhagem.canvas|Mapa de linhagem]] para seguir visualmente as duas origens, a modelagem e a verificação dos resultados.

## Trajeto de uma carga

O Airflow orquestra a ingestão das duas fontes. O dlt extrai os registros. O MinIO guarda as camadas. A Raw guarda Parquet imutável. Bronze, Silver e Gold persistem tabelas Delta. O dbt com DuckDB transforma e testa os dados. O Power BI consome uma publicação validada da estrela. [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]] detalha a decisão de 13/12/2026 e os testes pendentes. [[arquitetura_e_stack_tecnologica|Arquitetura e stack]] · [[Camadas e metadados de carga]]

| Componente | Responsabilidade no desenho |
| --- | --- |
| API do Ceará Transparente / Amazon S3 | Contratos / cadastro anual de unidades gestoras com códigos de órgão. O MinIO é o armazenamento interno do projeto. [[Fonte - Contratos do Ceará Transparente]] · [[Fonte - Cadastro de órgãos no S3]] |
| dlt + Airflow | Paginar e registrar estado de ingestão, orquestrar dependências, retentativas e logs de execução. |
| MinIO + Parquet | Preservar as extrações Raw por data e desacoplar armazenamento e processamento. |
| Delta Lake (`delta-rs`) | Gravar tabelas transacionais na Bronze, na Silver e na Gold. Validar em desenvolvimento o escritor, a leitura por versão e a retomada após falhas. |
| DuckDB + dbt-duckdb | Ler dados via extensões previstas `httpfs` e `delta`, tipar, modelar, testar e documentar transformações. |
| dbt Docs / Power BI | Publicar linhagem e dicionário / responder às seis perguntas sobre a Gold. |

## Limites da primeira entrega

O desenho prevê um servidor Ubuntu com 8 GB de RAM. A política de IA orienta priorizar processamento incremental ou em fluxo e DuckDB para volumes que não cabem confortavelmente em memória. Valide lotes e concorrência no ambiente real. [[infraestrutura_colaborativa_e_dataops|Infraestrutura e DataOps]] · [[polotica_e_guia_de_uso_de_ia|Política de uso de IA]]

Spark ou PySpark é uma evolução condicionada ao limite de um nó. Trino atende um possível cenário de consumo concorrente e federado. OpenMetadata ou DataHub são opções quando crescer a necessidade de catálogo. Esses itens pertencem ao roadmap futuro da arquitetura. [[arquitetura_e_stack_tecnologica|Arquitetura e stack]]

Os caminhos físicos variam entre os dois guias. Registre a convenção operacional em [[Q-06 - Buckets e prefixos por ambiente]].
