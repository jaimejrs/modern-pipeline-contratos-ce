# Product Backlog Building (PBB) — Inteligência sobre Contratos Públicos

Este documento consolida o planejamento ágil do projeto **Inteligência sobre Contratos Públicos (Ceará Transparente)**, estruturado sobre a Arquitetura Medalhão com Open Modern Data Stack (`MinIO`, `dlt`, `DuckDB`, `dbt`, `Airflow` e `Power BI`).

---

## 1. Canvas do Product Backlog Building (PBB)

### Contexto do Produto
* **Produto:** Plataforma de Inteligência sobre Contratos Públicos (Ceará Transparente).
* **Para quem:** Equipe de gestão pública, analistas de controle e mentores da DataDT 360.
* **Por quê:** Integrar dados de contratos públicos (API) com o cadastro oficial de órgãos (Amazon S3) em uma arquitetura confiável, auditável e escalável (Medalhão + Open Modern Data Stack) para responder às perguntas estratégicas de negócio no Power BI.

### Problemas vs. Expectativas
| Problemas Atuais (Dores) | Expectativas (Resultados Esperados) |
| :--- | :--- |
| Dados fragmentados entre API paginada e arquivos no S3, sem padronização de códigos de órgãos. | Pipeline automatizado, idempotente e rastreável (Raw $\rightarrow$ Bronze $\rightarrow$ Silver $\rightarrow$ Gold). |
| Risco de duplicação de contratos/valores em reexecuções ou alterações de vigência/valor. | Histórico preservado sem inflar totais, com evidências matemáticas de reconciliação ponta a ponta. |
| Contratos sem correspondência de órgão somem nas análises ou quebram relacionamentos. | Contratos órfãos preservados sob `"Órgão Não Encontrado"` e monitorados em indicador próprio. |
| Falta de visibilidade sobre concentração de gastos, fornecedores e contratos prestes a vencer. | Painel interativo no Power BI (`.pbip`) conciliado com o DW e acompanhado de catálogo de indicadores. |

### Personas
* **Gestor Público (Usuário Final):** Precisa acompanhar o volume financeiro contratado, concentração por órgão/fornecedor, evolução temporal e alertas de vencimento para tomada de decisão.
* **Analista de Controle / Auditor (Usuário Secundário):** Precisa confiar na integridade dos números, saber quantos contratos estão sem órgão mapeado e distinguir valor contratado de valor pago.
* **Equipe Técnica (Engenharia, Dados e BI):** Precisa de um ambiente colaborativo isolado (Servidor Ubuntu + Tailscale + Git + CI/CD) para desenvolver em paralelo sem quebrar o trabalho dos colegas.

---

## 2. Épicos (Features) e Definição do MVP

* **EP01 — Infraestrutura, Servidor & DataOps:** Provisionamento do servidor Ubuntu (8GB RAM), Tailscale, usuários SSH, Docker (`MinIO` + `Airflow`), monorepo GitHub e esteira CI/CD.
* **EP02 — Exploração e Ingestão (Raw & Bronze):** Inspeção da API e do S3, extração com `dlt` (paginação e *retries*), armazenamento Raw (Parquet 1:1) e Bronze (Delta Table com `MERGE` idempotente e logs de carga).
* **EP03 — Modelagem, Qualidade e DW (Silver & Gold):** Transformações em `dbt-duckdb`, preservação de zeros à esquerda, deduplicação do S3, histórico de alterações (SCD Tipo 2), tratamento de órfãos e Star Schema.
* **EP04 — Inteligência de Negócio (Power BI):** Conexão com a camada Gold, modelo semântico (`.pbip`), medidas DAX, visualizações das 6 perguntas de negócio e catálogo de indicadores.
* **EP05 — Validação, Documentação e Entrega:** Testes de reexecução, matriz de reconciliação (Stage/DW/BI), `dbt docs`, README e apresentação final.

> **Definição do MVP (Marco da Sprint 3 — 22/01):** Pipeline executável ponta a ponta (API + S3 $\rightarrow$ Gold) com idempotência validada, modelo dimensional populado e primeira versão do painel Power BI respondendo aos indicadores centrais (Valor Total, Órgãos, Fornecedores e Evolução Temporal) conciliados com o DW.

---

## 3. Product Backlog e Roadmap por Sprints

### Fase de Alinhamento (02/12 a 09/12/2026)
| Data | Cerimônia | Entregáveis Esperados |
| :--- | :--- | :--- |
| **03/12** | Kickoff | Alinhamento do desafio, papéis (Engenharia, Dados, BI) e arquitetura Medalhão aprovada. |
| **02–08/12** | Alinhamento da Equipe | PBB finalizado, backlog priorizado no Jira, definição do MVP e acordos de workflow Git. |
| **09/12** | Sprint Planning #1 | Definição do *Sprint Goal* da Sprint 1 e atribuição das primeiras histórias no Jira. |

---

### Sprint 1 — Execução: Base, Exploração e Arquitetura (09/12 a 18/12)
**Sprint Goal:** Ambiente colaborativo operacional no servidor Ubuntu, fontes de dados mapeadas e contratos de dados/modelagem acordados entre os 3 papéis.

| ID | Épico | História / PBI | Responsável | Critério de Aceite Principal |
| :--- | :--- | :--- | :--- | :--- |
| **US-01** | EP01 | Provisionar servidor Ubuntu (8GB), Tailscale, usuários SSH e acesso via VS Code Remote-SSH | Engenheiro | Os 3 integrantes conectam via SSH com usuários isolados. |
| **US-02** | EP01 | Subir `docker-compose.yml` (MinIO + Airflow) e criar buckets `lake-dev` e `lake-prod` | Engenheiro | Console MinIO e UI Airflow acessíveis via Tailscale. |
| **US-03** | EP01 | Estruturar monorepo no GitHub, `.env.example`, proteção da `main` e CI inicial (`ruff`, `sqlfluff`, `gitleaks`) | Engenheiro | PR de teste bloqueado se falhar lint ou conter segredo. |
| **US-04** | EP02 | Explorar API do Ceará Transparente (paginação, filtros, limites) e bucket S3 (estrutura de órgãos) | Engenheiro + Dados | Documento `docs/escopo_fontes.md` com endpoint, bucket, período e limitações. |
| **US-05** | EP03 | Desenhar modelo dimensional (Star Schema), granularidade da Fato e regras de associação (zeros à esquerda, órfãos, SCD2) | Analista de Dados | Diagrama e contrato de dados aprovados pela equipe. |
| **US-06** | EP04 | Mapear as 6 perguntas de negócio, definir regras de data (evolução e vigência) e criar wireframe + Gold mockada (`dbt seed`) | Analista de BI + Dados | Wireframe validado e projeto `.pbip` inicial versionado no Git. |

* **18/12:** Sprint Review #1 + Retrospectiva + Sprint Planning #2.

---

### Sprint 2 — Dados: Ingestão, Tratamento e Camadas Medalhão (21/12 a 08/01)
**Sprint Goal:** Dados reais da API e do S3 fluindo automaticamente até a camada Gold com idempotência, tratamento de histórico e testes de qualidade ativos.

| ID | Épico | História / PBI | Responsável | Critério de Aceite Principal |
| :--- | :--- | :--- | :--- | :--- |
| **US-07** | EP02 | Implementar extração `dlt` da API e S3 gravando 1:1 na camada Raw (Parquet comprimido) com tratamento de erros/retries | Engenheiro | Carga completa do período acordado no MinIO com metadados. |
| **US-08** | EP02 | Construir camada Bronze em Delta Table com `MERGE` (Upsert) idempotente e logs de carga (`_loaded_at`, `_batch_id`) | Engenheiro | Reexecução da carga não duplica registros na Bronze. |
| **US-09** | EP02 | Criar DAG no Airflow orquestrando Ingestão (Raw/Bronze) $\rightarrow$ Transformação (`dbt`) com registro de métricas/erros | Engenheiro | Pipeline executável ponta a ponta via Airflow. |
| **US-10** | EP03 | Desenvolver camada Silver no `dbt-duckdb`: tipagem, `LPAD` para zeros à esquerda, deduplicação do cadastro S3 e quarentena de inválidos | Analista de Dados | Zero multiplicação de contratos no join com órgãos. |
| **US-11** | EP03 | Implementar `dbt snapshots` (SCD Tipo 2) para alterações em contratos e construir camada Gold (`fct_contratos`, `dim_orgaos`, `dim_fornecedores`, `dim_tempo`) | Analista de Dados | Contratos órfãos mapeados para `sk_orgao = -1` (`"Órgão Não Encontrado"`). |
| **US-12** | EP03 | Configurar `dbt tests` (`unique`, `not_null`, `relationships`) e teste `warn` para monitoramento de órfãos | Analista de Dados | `dbt build` passa sem erros críticos nos dados reais. |

* **08/01:** Sprint Review #2 + Retrospectiva + Sprint Planning #3.

---

### Sprint 3 — Primeiro Incremento BI / Entrega do MVP (11/01 a 22/01)
**Sprint Goal:** Entregar o MVP funcional com o Power BI conectado à camada Gold real, CD automatizado ativo e indicadores principais reconciliados.

| ID | Épico | História / PBI | Responsável | Critério de Aceite Principal |
| :--- | :--- | :--- | :--- | :--- |
| **US-13** | EP01 | Configurar Self-Hosted Runner no servidor Ubuntu e workflow CD (`cd_deploy.yml`) para deploy automático em `lake-prod` | Engenheiro | Merge na `main` atualiza produção e roda `dbt build --target prod`. |
| **US-14** | EP04 | Configurar conexão oficial entre camada Gold (MinIO/DuckDB via Tailscale) e Power BI Desktop (`.pbip`) | Analista de BI + Engenheiro | Atualização dos dados no Power BI sem intervenção manual em arquivos. |
| **US-15** | EP04 | Construir modelo semântico e medidas DAX core: Valor Total Contratado, Ranking de Órgãos, Ranking de Fornecedores e Evolução Temporal | Analista de BI | 4 das 6 perguntas de negócio respondidas no painel. |
| **US-16** | EP05 | Executar primeira rodada de reconciliação (Bronze $\times$ Gold $\times$ Power BI) para o mesmo recorte temporal | Analista de Dados + BI | Contagens e somas batem 100% entre SQL no DW e cartões no BI. |

* **22/01:** Sprint Review #3 (Validação do MVP) + Retrospectiva + Sprint Planning #4.

---

### Sprint 4 — Evolução: Indicadores Avançados, Qualidade e UX (25/01 a 05/02)
**Sprint Goal:** Completar 100% das perguntas de negócio no painel, refinar usabilidade e coletar evidências formais de resiliência do pipeline.

| ID | Épico | História / PBI | Responsável | Critério de Aceite Principal |
| :--- | :--- | :--- | :--- | :--- |
| **US-17** | EP04 | Implementar página/visão de **Contratos Próximos do Vencimento** (data de referência + faixas de proximidade) | Analista de BI | Regra de janela de vencimento documentada e visível no painel. |
| **US-18** | EP04 | Implementar visão de **Qualidade e Governança** exibindo quantidade e detalhamento de contratos sem correspondência de órgão | Analista de BI + Dados | Responde diretamente à 6ª pergunta de negócio e destaca limitações (contratado $\neq$ pago). |
| **US-19** | EP04 | Refinar UX/UI do painel (filtros coerentes, *tooltips*, navegação entre páginas e notas metodológicas) | Analista de BI | Painel limpo, intuitivo e revisado pela equipe. |
| **US-20** | EP05 | Executar bateria formal de testes de idempotência (reexecução dupla) e cenários de alteração de contrato | Engenheiro + Dados | Evidências salvas (logs Airflow + queries antes/depois) comprovando ausência de duplicação. |

* **05/02:** Sprint Review #4 + Retrospectiva + Sprint Planning #5.

---

### Sprint 5 — Finalização: Documentação, Catálogos e Congelamento (08/02 a 19/02)
**Sprint Goal:** Repositório pronto para auditoria externa, documentação completa publicada e produto congelado para a apresentação.

| ID | Épico | História / PBI | Responsável | Critério de Aceite Principal |
| :--- | :--- | :--- | :--- | :--- |
| **US-21** | EP05 | Publicar `dbt docs` (Catálogo de Dados + Linhagem) no servidor e finalizar mapeamento origem-destino | Analista de Dados | Dicionário de dados completo acessível e versionado. |
| **US-22** | EP05 | Finalizar Catálogo de Indicadores (`bi/catalogo_indicadores.md`) e relatório final de conciliação DW $\times$ Power BI | Analista de BI + Dados | Todas as medidas DAX documentadas com fórmula e evidência de conciliação. |
| **US-23** | EP05 | Redigir `README.md` executivo (setup, arquitetura, limitações conhecidas, ADRs e contribuição individual) e testar reprodutibilidade | Todos | Outro integrante consegue clonar e rodar o ambiente seguindo apenas o README. |
| **US-24** | EP01 | Congelamento de versão (`release v1.0`), auditoria final de segurança (zero credenciais no Git) e backup da base Gold | Engenheiro | Tag `v1.0` publicada na `main` com CI/CD verde. |

* **19/02:** Sprint Review Final + Retrospectiva Final.

---

### Reta Final e Apresentação (22/02 a 05/03/2027)
| Data | Atividade | Foco da Equipe |
| :--- | :--- | :--- |
| **22–25/02** | Preparação da Apresentação | Montagem do storytelling (problema $\rightarrow$ arquitetura $\rightarrow$ demo ao vivo $\rightarrow$ evidências de qualidade $\rightarrow$ aprendizados). |
| **26/02** | Ensaio Geral | Simulação cronometrada da demo (Airflow + `dbt docs` + Power BI) e divisão de falas por papel. |
| **28/02** | Encerramento do Projeto | Entrega formal do link do repositório, PBIX/PBIP e artefatos finais. |
| **01–05/03** | Apresentação aos Mentores | Demonstração do BI, defesa das decisões técnicas e avaliação da gestão do projeto. |

---

## 4. Configuração Recomendada no Jira

* **Colunas do Board (Workflow):** `Backlog` $\rightarrow$ `Selected for Sprint` $\rightarrow$ `In Progress` $\rightarrow$ `In Review (PR)` $\rightarrow$ `Validation (QA)` $\rightarrow$ `Done`.
* **Labels Obrigatórias:** `eng-dados`, `ana-dados`, `ana-bi`, `mvp`, `dataops`, `qualidade`.
* **Definition of Done (DoD):** Uma história só vai para `Done` quando:
  1. Código/modelo está em Pull Request aprovado por pelo menos 1 colega e mergeado na `main`.
  2. Pipeline de CI (`ruff`, `sqlfluff`, `gitleaks`, `dbt parse`) passou sem erros.
  3. Critérios de aceite validados com evidência (print de log, query de conciliação ou teste `dbt`).
  4. Documentação correspondente (YAML do `dbt`, ADR ou catálogo de indicadores) atualizada.