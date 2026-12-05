# AGENTS — modern-pipeline-contratos-ce

Este arquivo é a **fonte única de verdade** para agentes e assistentes de IA (ChatGPT/Codex, Claude/Claude Code e demais ferramentas) que atuam neste monorepo do projeto **Inteligência sobre Contratos Públicos (Ceará Transparente)**.

Para instruções detalhadas de navegação e taxonomia do cofre Obsidian, leia também `vault/AGENTS.md`.

---

## 1. Mapa do Monorepo e Arquitetura

- `ingestion/`: extração `dlt` (API Ceará Transparente e Amazon S3) → Raw (Parquet 1:1) e Bronze (Delta Lake `delta-rs` com `MERGE`).
- `airflow/`: DAGs de orquestração, dependências, retentativas e logs.
- `transform/`: projeto `dbt-duckdb` para Silver (tipagem, limpeza, deduplicação, SCD2 via snapshots) e Gold (Star Schema).
- `bi/`: projeto Power BI (`.pbip`), catálogo de indicadores e documentação semântica.
- `docs/`: documentação operacional complementar e prompts do time (`docs/prompts/`).
- `scripts/`: scripts utilitários e validações de CI (`scripts/validate_vault.py`).
- `vault/`: cofre Obsidian compartilhado com requisitos, planejamento, evidências, decisões e contexto de IA.

**Restrição de hardware:** o servidor central é um **Ubuntu Server de 8 GB RAM** (com 4 GB de swap). Priorize leitura em fluxo/gerador página a página no `dlt` e processamento em `DuckDB`; evite carregar datasets grandes em memória com Pandas.

---

## 2. Regras de Negócio Inegociáveis

1. **Preservar zeros à esquerda** em códigos de órgãos (`cod_orgao`, `cod_secretaria`, `cod_gestora`, `cod_concedente`) e documentos (`plain_cpf_cnpj_financiador`) como texto.
2. **Deduplicar o cadastro de órgãos do S3** antes da junção; a associação nunca pode multiplicar contratos ou valores.
3. **Preservar contratos órfãos** sem correspondência no cadastro com chave `sk_orgao = -1` (*"Órgão Não Encontrado"*), mantendo seus valores nos totais e monitorando-os em indicador próprio.
4. **Idempotência e histórico (SCD Tipo 2):** reexecuções na Bronze (`MERGE`) e alterações históricas na Silver (`dbt snapshots`) não podem duplicar contratos nem somar versões distintas como contratos separados.
5. **Valor contratado ≠ valor pago:** nunca apresentar valor contratado como pago; pagamentos exigem fonte própria conciliada (`Caso da mentoria, p. 4`).

---

## 3. Como Ler o `/vault` Antes de Agir

1. Comece por `vault/06 Contexto e IA/Contexto essencial.md`.
2. Abra a ficha da tarefa correspondente:
   - Engenharia, ingestão, MinIO, Airflow, CI/CD → `vault/06 Contexto e IA/CTX-01 - Engenharia e operação.md`
   - Modelagem, SCD2, testes, reconciliação → `vault/06 Contexto e IA/CTX-02 - Modelagem e qualidade.md`
   - Indicadores, filtros, DAX, Power BI → `vault/06 Contexto e IA/CTX-03 - Indicadores e Power BI.md`
   - Sprints, aceite, entrega, review → `vault/06 Contexto e IA/CTX-04 - Planejamento e entrega.md`
3. Recupere a história (`US-XX`), questão (`Q-XX`) ou indicador (`IND-XX`) pelo ID e confirme a fonte primária (página do PDF em `vault/90 Fontes/Enunciado pesquisável.md` ou seção dos originais em `vault/90 Fontes/Originais/`).

---

## 4. Regras Obrigatórias de Edição do `/vault` por LLMs

Sempre que uma sessão produzir decisão, evidência, perfil de dados, mudança de arquitetura ou progresso relevante, **atualize o `/vault`** seguindo estritamente estas regras:

### 4.1. Permissões por pasta
- **Somente leitura (PROIBIDO alterar):** `vault/90 Fontes/Originais/**` (fontes primárias imutáveis com SHA-256 em `vault/90 Fontes/Fontes do projeto.md`).
- **Criação e edição esperada:** `vault/05 Decisões e evidências/` (use arquivos individuais por decisão, evidência ou sessão para evitar conflitos de merge).
- **Edição controlada (em branch/PR):** `vault/01 Projeto/`, `vault/02 Planejamento/`, `vault/03 Dados/`, `vault/04 BI e qualidade/`, `vault/06 Contexto e IA/`.
- **Alteração restrita (somente sob pedido explícito):** `vault/07 Modelos/**`, `AGENTS.md`, `CLAUDE.md`, `vault/AGENTS.md`.

### 4.2. Integridade, taxonomia e evidências
1. **Use os modelos de `vault/07 Modelos/`** ao criar novas notas (`Modelo - Decisão técnica.md`, `Modelo - Evidência de validação.md`, `Modelo - Sessão e passagem de contexto.md`, etc.).
2. **Preserve o frontmatter YAML obrigatório:** `id`, `tipo`, `estado`, `resumo`, `tags` e `fontes`. **Nunca altere nem remova o `id`** ao renomear uma nota.
3. **Assinatura obrigatória em toda nota criada ou editada:** sempre preencha/atualize no frontmatter:
   - `atualizado_por`: papel e nome do integrante responsável pela sessão (`"DE - Jaime"`, `"DA - Renan"` ou `"BI - Felipe"`). Se não souber quem está conduzindo a sessão, **pergunte antes de salvar**.
   - `atualizado_em`: data atual em `YYYY-MM-DD`.
   - `ultimo_resumo`: frase objetiva (1 linha) descrevendo o que mudou nesta atualização.
   - `apoio_ia`: ferramenta usada (`"Claude"`, `"ChatGPT"`, `"Nenhum"`, etc.).
   - Em notas vivas com seção `## Histórico de alterações`, acrescente 1 linha na tabela com data, papel/autor, apoio de IA e resumo.
4. **Controle de maturidade (`estado`):** toda nota nova criada por LLM deve nascer com `estado: "rascunho"` ou `estado: "proposto"`. **Nunca promova** uma nota para `"aprovado"`, `"resolvido"` ou `"verificado"` sem confirmação humana explícita com nome/papel e data registrados na nota.
5. **Cite a procedência** de cada regra ou afirmação (ex.: “Caso da mentoria, p. 3, §6”, “PBB, Sprint 2, US-10”, “EV-API-01”). Separe claramente: *o que está documentado/observado*, *o que segue aberto* e *qual teste resolve a dúvida*.
6. **Atualize os vínculos:** ao registrar uma evidência ou decisão, vincule-a na história (`US-XX`), na questão (`Q-XX`) ou em `vault/05 Decisões e evidências/Registro de decisões e evidências.md`.

---

## 5. Segurança, Privacidade e Qualidade de Código

- **Repositório público:** **nunca** grave credenciais, tokens, `.env`, URLs assinadas, dumps brutos, payloads integrais da API/S3 ou dados pessoais nominais (como CPFs não mascarados) em código, commits ou notas do `/vault`.
- Em evidências e prompts, use apenas **esquema (DDL), agregados, hashes, erros saneados e 3 a 5 linhas sintéticas**.
- Em código Python, SQL e DAX, aplique boas práticas de Clean Code (**revisão `ponytail`**) e valide localmente antes de commitar:
  - Código: `ruff`, `sqlfluff`, `dbt parse` / `dbt build`.
  - Vault: `python scripts/validate_vault.py`.

---

## 6. Protocolo de Autonomia Git para LLMs

Os agentes têm permissão para **criar branches e realizar commits locais**, seguindo rigorosamente este fluxo:

1. **Sincronizar antes de editar:** verifique `git status` e parta sempre da `main` atualizada (`git pull --ff-only origin main` quando aplicável).
2. **Nunca commitar ou fazer push direto na `main`.** Crie uma branch curta seguindo o padrão:
   - Código: `feat/eng-<descricao>`, `feat/dados-<descricao>`, `feat/bi-<descricao>` ou `fix/<papel>-<descricao>`
   - Documentação / Vault: `docs/eng-<descricao>`, `docs/dados-<descricao>`, `docs/bi-<descricao>` ou `docs/ia-<descricao>`
3. **Commits pequenos e semânticos:**
   - Exemplos: `feat(US-07): adiciona extrator paginado dlt da API`, `docs(EV-S3-01): registra profiling inicial do S3`.
4. **Rodar validações antes do commit:** execute `python scripts/validate_vault.py` sempre que tocar em `vault/` e os linters aplicáveis quando tocar em código.
5. **Proibições absolutas:** nunca executar `git push --force`, nunca reescrever histórico compartilhado e nunca aprovar/mergear PR sem revisão humana e CI verde.
