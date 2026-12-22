# Modern Pipeline — Contratos Públicos do Ceará (`modern-pipeline-contratos-ce`)

> **Status: Em desenvolvimento.** Monorepo de engenharia de dados para contratos públicos do Ceará (API Ceará Transparente + cadastro de unidades gestoras em CSV/S3) sobre Arquitetura Medalhão com Open Modern Data Stack (`dlt`, `MinIO`, `Delta Lake`, `DuckDB`, `dbt`, `Apache Airflow` e `Power BI`).

## Resumo do que já funciona

A ingestão histórica pode ser retomada após uma interrupção. Na [conciliação documentada no PR 25](https://github.com/jaimejrs/modern-pipeline-contratos-ce/pull/25), conferi **636.943 IDs da API** e **5.023 chaves anuais do CSV** contra **293 manifestos**. O [MERGE em Delta Lake](https://github.com/jaimejrs/modern-pipeline-contratos-ce/pull/27) preserva a observação mais recente de cada contrato, e os [testes automatizados](tests/test_bronze_merge.py#L57-L78) reproduzem a chegada de um lote antigo e o empate de instante observado.

## Entregas atuais, testes e próximos passos

### Entregas concluídas

- **Ingestão Raw retomável ([`ingestion/raw_history.py`](ingestion/raw_history.py), [`ingestion/raw_pilot.py`](ingestion/raw_pilot.py)):** captura paginada da API Ceará Transparente e download verificado por SHA-256 do CSV de unidades gestoras, com manifestos `_manifest.json` por lote.
- **Camada Bronze em Delta Lake ([`ingestion/bronze_bootstrap.py`](ingestion/bronze_bootstrap.py), [`ingestion/bronze_merge.py`](ingestion/bronze_merge.py)):** carga inicial e `MERGE` incremental por chave de negócio (`id` em contratos; `(ano, codigo)` em unidades) com guarda temporal `_observed_at`.
- **Piloto Silver com SCD2 ([`transform/silver_piloto/`](transform/silver_piloto/)):** modelos dbt-duckdb, snapshot SCD2 (`snap_contratos.yml`) e testes sobre dados sintéticos.
- **CI automatizada ([`.github/workflows/`](.github/workflows/)):** testes de ingestão/Delta em Python 3.11 e 3.14, lint (`ruff`, `sqlfluff`), `dbt build` do piloto, Gitleaks e validação de commits/governança.

### Como executar os testes localmente

```bash
git clone https://github.com/jaimejrs/modern-pipeline-contratos-ce.git
cd modern-pipeline-contratos-ce
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-ingestion.txt
python -m unittest discover -s tests -v
```

### Próximos passos (em desenvolvimento)

- Conectar a camada Silver dbt-duckdb diretamente às tabelas Bronze reais no MinIO/Delta.
- Consolidar a camada Gold dimensional e os testes de reconciliação de ponta a ponta.
- Orquestrar a ingestão incremental e as transformações em DAGs do Apache Airflow (`airflow/`).
- Conectar o modelo semântico Power BI (`bi/`) às tabelas Gold publicadas.

## Decisão de arquitetura: MERGE em Delta Lake (`>`) vs. Apache Iceberg (`>=`)

Este repositório e o [Lakehouse de transparência pública do Ceará (PySpark + Iceberg)](https://github.com/jaimejrs/lakehouse-transparencia-ceara) protegem a base contra reprocessamento fora de ordem, mas adotam comparadores diferentes conforme a granularidade temporal de cada fonte:

| Projeto | Motor / Formato | Chave temporal | Regra no `MERGE` | Efeito em dois lotes divergentes na mesma data |
|---|---|---|---|---|
| [`lakehouse-transparencia-ceara`](https://github.com/jaimejrs/lakehouse-transparencia-ceara/blob/main/src/spark_jobs/silver_job.py#L225-L241) | PySpark + Apache Iceberg | `_data_extracao` (`DATE`, partição diária) | `s._data_extracao >= t._data_extracao` | O segundo lote da mesma data **atualiza** o registro anterior, pois uma reextração no mesmo dia substitui a coleta anterior daquela partição. |
| [`modern-pipeline-contratos-ce`](ingestion/bronze_merge.py#L84-L94) | Python + Delta Lake (`deltalake`) | `_observed_at` (`TIMESTAMP UTC` do manifesto Raw) | `source._observed_at > target._observed_at` | Dois lotes com o **mesmo instante UTC** mantêm o registro existente (`unchanged`); uma nova captura com **instante estritamente posterior** no mesmo dia atualiza o registro. |

A diferença é verificada por testes automatizados nos dois projetos: em [`tests/test_bronze_merge.py`](tests/test_bronze_merge.py), `test_diverging_values_same_date_require_strictly_newer_timestamp` testa dois valores divergentes para o mesmo contrato na mesma data (mesmo timestamp preservado vs. timestamp posterior atualizado).

## Estrutura do Repositório

```text
modern-pipeline-contratos-ce/
├── ingestion/          # Extração Raw (API Ceará Transparente e S3) e Bronze Delta
├── airflow/            # DAGs de orquestração (em desenvolvimento)
├── transform/          # Modelos, snapshots (SCD2) e testes dbt-duckdb (Silver e Gold)
├── bi/                 # Projeto Power BI (.pbip) e catálogo de indicadores
├── docs/               # Escopo de fontes e notas técnicas
├── scripts/            # Validadores de CI (commits e governança do /vault)
├── tests/              # Testes automatizados da ingestão Raw e MERGE Bronze Delta
├── vault/              # Cofre Obsidian de documentação, decisões e evidências
├── CONTRIBUTING.md     # Onboarding do Obsidian, fluxo de PRs e governança de IA
└── .env.example        # Modelo de variáveis de ambiente (sem credenciais reais)
```

## Contribuição, Obsidian e Governança

Instruções de configuração do cofre Obsidian (`/vault`), padrão de branches/commits, política de revisão em Pull Requests e governança para agentes de IA (`AGENTS.md` e `CLAUDE.md`) estão centralizadas em [`CONTRIBUTING.md`](CONTRIBUTING.md).
