# Arquitetura de Dados e Stack Tecnológica — Inteligência sobre Contratos Públicos

## 1. Visão Geral da Arquitetura
Em substituição ao modelo tradicional de *Staging Area* única, este projeto adota a **Arquitetura Medalhão** (*Raw*, *Bronze*, *Silver* e *Gold*) estruturada sobre uma **Open Modern Data Stack**. 

A escolha prioriza ferramentas *open-source* leves, orientadas a Python e SQL, garantindo baixa curva de aprendizado para a equipe, execução local/containerizada simplificada e desacoplamento total entre armazenamento e computação.

### Fluxo de Dados (End-to-End)
```text
[API Ceará Transparente] ──┐
                           ├──> [dlt + Airflow] ──> [MinIO: Raw (Parquet)]
[Bucket S3 (Órgãos)] ──────┘                                │
                                                            ▼
                                               [MinIO: Bronze (Delta Lake)]
                                                            │
                                                      [dbt + DuckDB]
                                                            │
                                                            ▼
                                               [MinIO: Silver (Delta/Parquet)]
                                                            │
                                                      [dbt + DuckDB]
                                                            │
                                                            ▼
                                               [MinIO: Gold / DW Dimensional]
                                                            │
                                                            ▼
                                                       [Power BI]
```

---

## 2. Stack Tecnológica e Papéis

| Camada / Função | Ferramenta | Papel e Justificativa Técnica |
| :--- | :--- | :--- |
| **Armazenamento (Object Storage)** | **MinIO** | Data Lake local compatível com a API do Amazon S3. Armazena todas as camadas de forma desacoplada e organizada em *buckets* distintos. |
| **Ingestão de Dados** | **dlt** (*data load tool*) | Biblioteca Python que gerencia paginação da API, normalização de JSON, controle de estado incremental, evolução de esquema e gravação otimizada. |
| **Orquestração** | **Apache Airflow** | Agenda, monitora e gerencia dependências das pipelines (DAGs), garantindo retentativas automáticas, controle de falhas e logs de execução. |
| **Formato de Tabela (ACID)** | **Delta Lake** (`delta-rs`) | Garante transações ACID, *schema enforcement* e operações de `MERGE` (Upsert) na camada Bronze, assegurando idempotência nas cargas. |
| **Engine de Processamento** | **DuckDB** | Motor analítico *in-process* de alta performance. Lê e escreve diretamente no MinIO via extensões `httpfs` e `delta`, dispensando clusters pesados na fase inicial. |
| **Transformação e Modelagem** | **dbt** (`dbt-duckdb`) | Estrutura todas as regras de negócio, limpeza, modelagem dimensional (Fatos e Dimensões) e testes automatizados de qualidade em SQL modular. |
| **Catálogo e Linhagem** | **dbt Docs** | Gera automaticamente a documentação técnica, linhagem de dados (*data lineage*) e dicionário de dados a partir dos arquivos `schema.yml`. |
| **Visualização e BI** | **Power BI** | Camada de consumo analítico conectada ao modelo dimensional da camada Gold para resposta às perguntas de negócio. |

---

## 3. Detalhamento das Camadas (Arquitetura Medalhão)

### 3.1. Camada Raw (`s3://raw/`)
* **Objetivo:** Preservar a cópia fiel (1:1) dos dados extraídos das fontes originais (API do Ceará Transparente e arquivos de órgãos).
* **Formato:** Arquivos **Parquet** comprimidos (`Snappy` ou `Zstd`), particionados por data de extração (`year=/month=/day=`).
* **Características:** Imutável (*append-only*), garantindo rastreabilidade e capacidade de reprocessamento histórico sem necessidade de consultar a API novamente.

### 3.2. Camada Bronze (`s3://bronze/`)
* **Objetivo:** Consolidar os dados brutos em tabelas estruturadas com controle transacional e metadados de auditoria.
* **Formato:** **Delta Table** (1:1 em relação aos campos da Raw, acrescida de metadados técnicos).
* **Metadados Adicionados:** `_loaded_at` (timestamp da carga), `_source_file` (origem), `_batch_id` (identificador da execução) e `_record_hash` (hash para detecção de alterações).
* **Operação:** `MERGE` (Upsert) utilizando a chave natural do contrato/órgão, garantindo que reexecuções não gerem registros duplicados.

### 3.3. Camada Silver (`s3://silver/`)
* **Objetivo:** Higienização, padronização, tipagem forte, deduplicação e rastreamento de histórico.
* **Processamento:** Executado via `dbt` + `DuckDB`.
* **Regras Aplicadas:**
  * Padronização de códigos de órgãos preservando zeros à esquerda (`VARCHAR` / `LPAD`).
  * Conversão explícita de datas e valores monetários.
  * Implementação de **SCD Tipo 2** via `dbt snapshots` para preservar o histórico de alterações em contratos vigentes sem duplicar valores na camada analítica.

### 3.4. Camada Gold (`s3://gold/`)
* **Objetivo:** Data Warehouse Dimensional (Star Schema) otimizado para leitura e consumo no Power BI.
* **Processamento:** Executado via `dbt` + `DuckDB`.
* **Estrutura:**
  * **Tabelas Fato:** Granularidade bem definida (ex.: `fato_contratos`), contendo apenas métricas aditivas/semi-aditivas e chaves substitutas (*Surrogate Keys*).
  * **Tabelas Dimensão:** `dim_orgaos`, `dim_fornecedores`, `dim_tempo` (calendário).
  * **Tratamento de Integridade:** Contratos sem correspondência no cadastro de órgãos recebem chave padrão (`sk_orgao = -1` — *"Órgão Não Encontrado"*), garantindo que nenhum valor financeiro seja perdido na junção.

---

## 4. Garantia de Qualidade e Governança

1. **Idempotência:** Reexecutar uma DAG no Airflow para o mesmo período não altera os totais financeiros, garantida pelo `MERGE` na camada Bronze e modelos incrementais no `dbt`.
2. **Testes Automatizados (`dbt tests`):**
   * `unique` e `not_null` nas chaves primárias e substitutas.
   * `relationships` para validar integridade referencial entre Fato e Dimensões.
   * Alertas (`severity: warn`) para monitorar o volume de contratos sem correspondência de órgão.
3. **Segurança e Credenciais:** Chaves de acesso da API, credenciais do S3/MinIO e configurações do Airflow são gerenciadas exclusivamente via variáveis de ambiente (`.env` fora do controle de versão), mantendo apenas um arquivo `.env.example` no repositório.

---

## 5. Estratégia de Escalabilidade (Roadmap Futuro)

A arquitetura foi desenhada para evitar *over-engineering* na entrega inicial, mas permite evolução modular caso o volume de dados aumente ou novas frentes (como Ciência de Dados) sejam incorporadas:

### 5.1. Escala de Processamento (Big Data / Spark)
* **Cenário:** O volume de dados ultrapassa a capacidade de processamento em memória de um único nó (DuckDB).
* **Evolução:** Como os dados já estão armazenados em formato aberto (**Parquet/Delta Lake**) no MinIO, basta substituir o adaptador `dbt-duckdb` pelo **`dbt-spark`** (ou jobs PySpark) apontando para os mesmos *buckets*, sem alterar a ingestão ou as regras SQL de negócio.

### 5.2. Escala de Consumo e Federação (Trino)
* **Cenário:** Múltiplos consumidores simultâneos (Power BI, analistas ad-hoc, notebooks de Data Science) precisando consultar o Data Lake via SQL distribuído.
* **Evolução:** Introdução do **Trino** como camada de consulta federada sobre a camada Gold/Silver no MinIO, centralizando governança de acesso e conectividade JDBC/ODBC.

### 5.3. Escala de Governança (Catálogo Dedicado)
* **Cenário:** Aumento expressivo no número de tabelas, domínios e equipes consumindo dados.
* **Evolução:** Migração dos metadados gerados pelo `dbt Docs` para um catálogo de dados corporativo *open-source* (como **OpenMetadata** ou **DataHub**).