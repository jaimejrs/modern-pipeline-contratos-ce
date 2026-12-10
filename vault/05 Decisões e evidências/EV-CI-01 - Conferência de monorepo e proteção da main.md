---
id: "EV-CI-01"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-10"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-10"
ultimo_resumo: "Distinguiu Ruff executado de SQLFluff e dbt ainda condicionais na SCRUM-105."
apoio_ia: "ChatGPT"
resumo: "Conferência de monorepo e proteção da main para SCRUM-102, com preparação dos ensaios de lint e segredo."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
historias:
  - "[[US-03 - Monorepo e CI]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "[[product_backlog_building]]"
  - "https://github.com/jaimejrs/modern-pipeline-contratos-ce/settings/branch_protection_rules/87411012"
  - "https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks"
  - "https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches"
---

# EV-CI-01 - Conferência de monorepo e proteção da main

## Execução

Conferência em 2026-12-10 por ChatGPT em apoio a DE - Jaime, autorizada na sequência SCRUM-101, SCRUM-102, SCRUM-103 e SCRUM-104. Base examinada: main no commit 11d94d25a5ac4ee2ebd9df4d7e04de41b0f69f1e. Leitura de arquivos por conector GitHub; detalhes da proteção lidos na interface autenticada porque o conector retornou 403 nesse endpoint. Não houve tentativa de merge com falha ou alteração na regra de proteção nesta conferência.

A SCRUM-101 teve sua descrição preenchida com os resultados já integrados pelo PR #10 e foi movida para Concluído. Essa entrega documental está em [[DEC-OPS-01 - Revogação manutenção e backup do servidor]]; não representa restauração funcional integral.

## Recorte e método

| Cenário | Esperado | Observado | Interpretação |
| --- | --- | --- | --- |
| Monorepo | Pastas de engenharia, transformação, BI e documentação | ingestion, airflow, transform, bi, docs, scripts e vault presentes | Estrutura conferida |
| Exemplo de ambiente | Campos sem valores reais | .env.example com placeholders | Modelo conferido; não audita todo o histórico de segredos |
| CODEOWNERS | Responsável explícito | Regra global para @jaimejrs | Política atual centraliza aprovação no administrador |
| PR e revisão | Exigência de PR e revisão | PR obrigatório, uma aprovação e Code Owner habilitados | Regra existente observada |
| Status checks | Checks necessários selecionados | Opção habilitada, mas interface mostra No required checks e No checks have been added | Lacuna: não comprova bloqueio por falha do CI |
| Atualização da branch | Base atualizada antes de merge | Opção habilitada | Sem checks selecionados não tem efeito, conforme aviso da interface |
| Bypass administrativo | Exceção identificada | Do not allow bypassing desmarcado | Administrador pode usar bypass; não afirmar bloqueio universal |
| Force push e exclusão | Desabilitados na main | Ambos desmarcados | Configuração conferida |
| Rulesets adicionais | Identificar regras sobrepostas | Endpoint retornou lista vazia | Não foi observada regra adicional |

## Correção preparada

Remover apenas os filtros de caminhos de ci_code.yml e ci_vault.yml, mantendo os gatilhos de pull_request para main, os nomes dos jobs e seus comandos. Assim, checks que passarem a ser obrigatórios poderão executar também em PRs de documentação ou outras pastas, evitando espera permanente por workflow omitido por filtro. ci_commits.yml e ci_security.yml já executam em todos os PRs para main.

Checks candidatos à obrigatoriedade após revisão e merge:

- Lint Python, SQL e compilação dbt.
- Verificar vazamento de credenciais.
- Validar mensagens de commits e título do PR.
- Validar integridade, assinatura do /vault e regras de LLMs.

Esta mudança não seleciona checks na regra da main nem remove o bypass administrativo. O workflow de ingestão continua com seu escopo específico; não foi proposto torná-lo obrigatório globalmente. O estágio dbt continua condicionado à presença de transform/dbt_project.yml; um check verde não prova execução de dbt quando esse projeto está ausente.

## Conclusão

SCRUM-102 permanece em análise até a revisão da correção e a seleção dos checks obrigatórios na proteção da main. Ensaios SCRUM-103 e SCRUM-104 devem usar branches exclusivas, sem merge: falha de lint deliberada e marcador de segredo estritamente sintético, respectivamente. Falhar no CI e bloquear merge são evidências diferentes. Validar o estado de merge sem usar bypass; não realizar merge negativo para demonstrar bloqueio.

Revisão humana desta evidência e do procedimento de ensaio pendente. Não houve credencial real, dump, ambiente privado ou payload de fonte adicionado.

## Histórico de alterações

| Data | Papel / Autor | Apoio IA | O que mudou |
| --- | --- | --- | --- |
| 2026-12-10 | DE - Jaime | ChatGPT | Registrou conferência, lacuna na proteção e correção proposta dos gatilhos do CI. |

## Complemento: validação dos checks em 2026-12-10

O PR [#11](https://github.com/jaimejrs/modern-pipeline-contratos-ce/pull/11) foi mesclado na main (commit `428a432d91f4b47fb4e9ba169aa801956aed7e33`). A API de leitura da branch confirmou `protected: true` e quatro `required_status_checks.contexts` associados ao GitHub Actions:

- `Lint Python, SQL e compilação dbt`.
- `Verificar vazamento de credenciais`.
- `Validar mensagens de commits e título do PR`.
- `Validar integridade, assinatura do /vault e regras de LLMs`.

A proteção indica `enforcement_level: non_admins`: os colaboradores estão sujeitos a esses checks; o proprietário mantém a possibilidade de bypass administrativo. O endpoint detalhado da proteção retornou 403 ao conector, portanto esta conferência dos nomes e da obrigatoriedade usa a leitura pública da branch. A exigência de PR, uma aprovação e Code Owner foi verificada na interface antes da alteração; a confirmação atual após salvar os checks foi informada por Jaime. Não foi realizado merge com falha para testar bloqueio.

| Task | Ensaio e resultado | Limite da evidência |
| --- | --- | --- |
| SCRUM-103 | [PR #12](https://github.com/jaimejrs/modern-pipeline-contratos-ce/pull/12): Ruff `F401`, importação não utilizada no arquivo de ensaio; [job de lint](https://github.com/jaimejrs/modern-pipeline-contratos-ce/actions/runs/48564689915/job/149216121521) falhou; outros três checks passaram. PR encerrado sem merge. | Falha observada e check obrigatório configurado para não administradores; não se tentou o botão de merge como colaborador. |
| SCRUM-104 | [PR #13](https://github.com/jaimejrs/modern-pipeline-contratos-ce/pull/13): marcador AWS sintético sem credencial real, [job Gitleaks](https://github.com/jaimejrs/modern-pipeline-contratos-ce/actions/runs/48564951162/job/149217059344) detectou uma ocorrência pela regra `aws-access-token` e falhou. PR encerrado sem merge. | O log oculta o valor; não foi testada tentativa de merge por colaborador. |

Os arquivos deliberadamente defeituosos permanecem apenas nos commits dos branches de ensaio e não entraram na main. O GitHub pode exibir opção de bypass ao proprietário; essa exceção foi preservada conforme a política já registrada em CODEOWNERS. A falha do lint no primeiro ensaio faz a etapa dbt ficar `skipped` naquele job; a disponibilidade de SQLFluff e dbt é assunto separado da SCRUM-105.

| Data | Papel / Autor | Apoio IA | O que mudou |
| --- | --- | --- | --- |
| 2026-12-10 | DE - Jaime | ChatGPT | Acrescentou os quatro checks obrigatórios e os resultados dos ensaios controlados SCRUM-103 e SCRUM-104. |

## Complemento: escopo real das validações da SCRUM-105

Em 2026-12-10, no [job do PR #14](https://github.com/jaimejrs/modern-pipeline-contratos-ce/actions/runs/48565189710/job/149217913103) (head `d2b2d44ab13ce470b33b59bb433cd9a4a90d2b85`), o workflow `.github/workflows/ci_code.yml` instalou Ruff, SQLFluff e dbt-duckdb. A etapa Python executou `ruff check ingestion/ airflow/ scripts/` e registrou `All checks passed!`. O ensaio anterior [PR #12](https://github.com/jaimejrs/modern-pipeline-contratos-ce/pull/12) confirmou também que uma violação F401 reprova o job.

| Validação | Condição no workflow | Resultado observado | Interpretação |
| --- | --- | --- | --- |
| Ruff | Arquivos Python em ingestion, airflow e scripts | Executado e aprovado no PR #14; falha F401 no PR #12 | Cobertura inicial comprovada para as pastas listadas |
| dbt parse | Existir `transform/dbt_project.yml` | Condição falsa; o script apenas imprimiu mensagem de projeto não inicializado | Compilação de modelos ainda não comprovada |
| SQLFluff | Mesma condição acima, após dbt parse | Comando não executado | Lint de SQL ainda não comprovado |

Na main examinada, `transform/` contém `models/.gitkeep` e não contém `dbt_project.yml`. O rótulo verde do job inclui a etapa condicional, mas não implica que dbt e SQLFluff rodaram. Para concluir a validação integral quando o projeto dbt for criado, observar no log `dbt parse --profiles-dir .` e `sqlfluff lint models/ --dialect duckdb` efetivamente executados, com modelos SQL existentes e resultados sem erros. Isso depende da implementação posterior do projeto dbt; não é necessário criá-lo apenas para alterar a aparência do check da Sprint 1.

| Data | Papel / Autor | Apoio IA | O que mudou |
| --- | --- | --- | --- |
| 2026-12-10 | DE - Jaime | ChatGPT | Registrou execução real do Ruff e o caráter condicional de dbt e SQLFluff na SCRUM-105. |
