# Política e Guia de Uso Responsável de IA

Este documento estabelece as diretrizes para o uso **permitido, estimulado, seguro e responsável** de ferramentas e agentes de Inteligência Artificial (Copilot, Cursor, Claude Code, Codex, ChatGPT, etc.) no projeto **Inteligência sobre Contratos Públicos (Ceará Transparente)**.

O objetivo é usar a IA como aceleradora de produtividade e qualidade técnica, sem comprometer a segurança das credenciais, a integridade das regras de negócio ou o domínio técnico individual da equipe.

---

## 1. Princípios Fundamentais

1. **Copiloto, Nunca Caixa-Preta (Regra da Explicabilidade):** Nenhum código Python, modelo SQL (`dbt`), DAG ou medida DAX gerado com apoio de IA pode entrar em um Pull Request se o autor não compreender e não souber explicar cada linha sem consultar o chat.
2. **Clean Code como Padrão (`ponytail`):** A skill **`ponytail`** deve ser utilizada ativamente em conjunto com a IA para estimular e garantir boas práticas de **Clean Code** (funções pequenas com responsabilidade única, nomes claros, eliminação de duplicidade, legibilidade e manutenibilidade).
3. **Validação Determinística Obrigatória:** Toda sugestão gerada por IA deve passar pelos validadores locais e de CI (`ruff`, `sqlfluff`, `gitleaks`, `dbt build` e reconciliação numérica) antes de ser considerada pronta.
4. **Privacidade e Segurança por Padrão:** Credenciais, chaves de acesso e volumes reais de dados brutos nunca devem ser expostos em prompts ou contextos automáticos de IA.

---

## 2. Preparação e Engenharia de Contexto

Para evitar retrabalho e reduzir alucinações, o contexto do projeto deve ser centralizado e versionado no repositório, garantindo que os 3 integrantes trabalhem sob as mesmas premissas:

* **Contexto Unificado no Repositório:** Manter na raiz um arquivo de instruções para agentes (ex.: `AGENTS.md`) referenciado pelas ferramentas utilizadas pela equipe, contendo:
  * Mapa da **Arquitetura Medalhão** (*Raw* Parquet 1:1 $\rightarrow$ *Bronze* Delta $\rightarrow$ *Silver/Gold* `dbt-duckdb` $\rightarrow$ Power BI `.pbip`).
  * Estrutura do monorepo e restrição de hardware do servidor (**Ubuntu 8GB RAM** — priorizar streaming/`dlt` e `DuckDB` em vez de carregar tabelas grandes em memória com Pandas).
  * Regras de negócio inegociáveis (zeros à esquerda em códigos de órgãos, deduplicação do S3, preservação de contratos órfãos com `sk_orgao = -1`, SCD Tipo 2 sem duplicar valores na Fato e distinção entre valor contratado e valor pago).
* **Uso da Skill `ponytail`:** Configurar e acionar a skill `ponytail` nas sessões de codificação e revisão assistida por IA para refatoração contínua, garantindo código limpo em Python, SQL e DAX.
* **Biblioteca de Prompts do Time (`docs/prompts/`):** Compartilhar templates padronizados para tarefas recorrentes do projeto, como:
  * Geração de documentação (`schema.yml`) e testes `dbt` (`unique`, `not_null`, `relationships`).
  * Revisão de código com foco em Clean Code (`ponytail`) e performance em DuckDB.
  * Criação de queries de reconciliação entre camadas e documentação de medidas DAX.

---

## 3. Segurança e Proteção de Dados (Guardrails)

Para cumprir rigorosamente a política de manter segredos fora do código e do controle de versão:

* **Bloqueio de Contexto Sensível:** Manter arquivos de exclusão (`.aiignore`, `.cursorignore`, `.claudeignore`) bloqueando a leitura automática de:
  * Arquivos de ambiente e segredos (`.env`, `*.pem`, `*.key`, `credentials/`).
  * Bases e dumps locais (`*.parquet`, `*.duckdb`, `*.csv`, `lake/`).
  * Logs de execução que possam conter tokens ou URLs autenticadas (`logs/`, `*.log`).
* **Minimização de Dados em Prompts:** Ao pedir ajuda para depurar transformações ou erros de carga, **nunca** cole arquivos inteiros ou respostas brutas completas da API/S3. Forneça apenas:
  * O esquema da tabela (DDL / `DESCRIBE`).
  * De 3 a 5 linhas de amostra sanitizadas ou sintéticas.
  * A mensagem de erro exata (sem chaves ou tokens).
* **Barreira Automatizada no CI:** O `gitleaks` permanece ativo na esteira de CI para bloquear qualquer Pull Request que contenha credenciais inseridas acidentalmente em trechos gerados por IA.

---

## 4. Diretrizes de Uso por Papel

| Papel | Onde a IA deve ser estimulada | Onde a validação humana é inegociável |
| :--- | :--- | :--- |
| **Engenheiro de Dados** | Estruturação de pipelines `dlt`, tratamento de paginação, `Dockerfile`, workflows de CI/CD, refatoração Clean Code (`ponytail`) e docstrings. | Lógica de `MERGE`/idempotência na Bronze, gestão de variáveis de ambiente/segredos e consumo de RAM no servidor de 8GB. |
| **Analista de Dados** | Escrita e refatoração de CTEs em SQL DuckDB, geração de `schema.yml`, `dbt tests`, macros e queries de reconciliação. | Granularidade da tabela Fato, regras de desempate no cadastro do S3, chaves do SCD Tipo 2 e conferência matemática dos totais. |
| **Analista de BI** | Estruturação e otimização de medidas DAX, revisão de textos/notas metodológicas e documentação do catálogo de indicadores. | Definição de datas de referência/vencimento, coerência de filtros cruzados e conciliação exata dos cartões com a camada Gold. |

---

## 5. Fluxo Diário e Checklist de Pull Request

Antes de abrir um Pull Request para a branch `main`, o autor deve seguir o ciclo: **Planejar o contrato $\rightarrow$ Desenvolver com IA + `ponytail` $\rightarrow$ Validar localmente $\rightarrow$ Revisar linha a linha**.

Todo Pull Request deve incluir a verificação dos itens abaixo:

- [ ] **Explicabilidade:** Revisei o código linha a linha e consigo explicar toda a lógica implementada.
- [ ] **Clean Code (`ponytail`):** O código segue padrões de legibilidade, responsabilidade única e passou nos linters (`ruff` / `sqlfluff`).
- [ ] **Segurança:** Nenhuma credencial, token ou dado sensível foi enviado em prompts ou inserido no código.
- [ ] **Qualidade e Reconciliação:** Testes automatizados (`dbt build` / `dbt test`) e conferências de valores passaram localmente.