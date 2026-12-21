# Modern Pipeline — Contratos Públicos do Ceará (`modern-pipeline-contratos-ce`)

Monorepo do projeto **Inteligência sobre Contratos Públicos (Ceará Transparente)**, estruturado sobre a Arquitetura Medalhão com Open Modern Data Stack (`MinIO`, `dlt`, `Delta Lake`, `DuckDB`, `dbt`, `Apache Airflow` e `Power BI`) e cofre Obsidian compartilhado em `/vault`.

## Estado atual

**Em desenvolvimento.** A ingestão histórica da API Ceará Transparente já pode ser retomada após falhas. A conciliação documentada no [PR 25](https://github.com/jaimejrs/modern-pipeline-contratos-ce/pull/25) conferiu 636.943 IDs da API e 5.023 chaves anuais do CSV contra 293 manifestos. O [MERGE em Delta Lake](https://github.com/jaimejrs/modern-pipeline-contratos-ce/pull/27) preserva a observação mais recente de cada contrato e possui [testes para lotes antigos](tests/test_bronze_merge.py). As demais camadas seguem em desenvolvimento.

## Estrutura do Repositório

```text
modern-pipeline-contratos-ce/
├── ingestion/          # Extração dlt (API Ceará Transparente e S3) e Bronze Delta
├── airflow/            # DAGs de orquestração
├── transform/          # Modelos, snapshots (SCD2) e testes dbt-duckdb (Silver e Gold)
├── bi/                 # Projeto Power BI (.pbip) e catálogo de indicadores
├── docs/               # Escopo de fontes e biblioteca de prompts
├── scripts/            # Validadores e utilitários (ex.: validate_vault.py)
├── vault/              # Cofre Obsidian compartilhado (documentação, decisões e evidências)
├── AGENTS.md           # Fonte única de verdade para agentes de IA (ChatGPT/Codex e geral)
├── CLAUDE.md           # Instruções raiz para Claude / Claude Code
└── .env.example        # Modelo de variáveis de ambiente (sem credenciais reais)
```

## Como Começar (Onboarding Rápido)

1. **Clonar o repositório:**
   ```bash
   git clone https://github.com/jaimejrs/modern-pipeline-contratos-ce.git
   cd modern-pipeline-contratos-ce
   ```
2. **Abrir a documentação no Obsidian:**
   - No Obsidian, escolha **Abrir pasta como cofre** (*Open folder as vault*) e selecione exclusivamente a subpasta `modern-pipeline-contratos-ce/vault`.
   - Ative os plugins nativos: **Bases**, **Busca**, **Backlinks** e **Modelos** (pasta `07 Modelos`).
3. **Configurar variáveis locais:**
   - Copie `.env.example` para `.env` e preencha apenas localmente. Nunca versione `.env` nem dados brutos.
4. **Validar alterações no `/vault` antes de abrir PR:**
   ```bash
   python scripts/validate_vault.py
   ```

## Fluxo Colaborativo e Uso de IA (Claude e ChatGPT)

- **Branch `main` protegida:** toda mudança entra via Pull Request com **1 aprovação humana** e checks de CI verdes.
- **Mensagens de commits e títulos de PR:** siga o [Padrão de commits e PRs](<vault/01 Projeto/Padrão de commits e PRs.md>); o CI verifica o formato nos PRs para `main`.
- **Padrão de branches:** `feat/eng-...`, `feat/dados-...`, `feat/bi-...` (código) e `docs/<papel>-...` (documentação/vault).
- **Governança de LLMs:** agentes com acesso ao repositório (Claude Code, Codex) seguem `CLAUDE.md` / `AGENTS.md`, podem criar branches e commits locais e devem manter `/vault` atualizado em `estado: "rascunho"` ou `"proposto"` para revisão humana no PR. No ChatGPT Web, use os blocos **Para enviar à IA** em `vault/06 Contexto e IA/`.

## Documentação Completa

Consulte `vault/00 - Comece aqui.md` no Obsidian ou navegue pela pasta `vault/`.
