---
id: "CONV-COMMITS"
tipo: "guia"
estado: "proposto"
resumo: "Convenção de mensagens de commit e títulos de PR para a equipe do Conecta BI."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "area/gestao"
  - "tema/dataops"
fontes:
  - "[[US-03 - Monorepo e CI]]"
  - "[[Backlog e fluxo no Jira]]"
  - "[[product_backlog_building]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-06"
ultimo_resumo: "Propôs formato de commits e títulos de PR com validação automática no CI."
apoio_ia: "ChatGPT"
---

# Padrão de commits e PRs

## Regra para a equipe

Use o mesmo formato na **primeira linha de cada commit** e no **título do Pull Request**:

```text
tipo(escopo): descrição objetiva da mudança
```

- `tipo`: um dos valores da tabela abaixo, sempre minúsculo.
- `escopo`: prefira o ID principal do trabalho, como `US-07`, `Q-03`, `EV-S3-01`, `IND-02` ou `CTX-01`. Para manutenção sem ID, use uma área minúscula, como `repo`, `vault`, `airflow`, `dbt` ou `bi`. Um único escopo por título; cite outros IDs no corpo do PR.
- `descrição`: comece após `: ` e diga o que mudou com verbo claro. Use até **100 caracteres na linha inteira**. Não termine com ponto.
- Escreva um commit por mudança lógica. Corpo é opcional; quando necessário, explique motivo, impacto e validação em linhas separadas após uma linha em branco.

| Tipo | Quando usar | Exemplo |
| --- | --- | --- |
| `feat` | Nova funcionalidade | `feat(US-07): adiciona extração paginada da API` |
| `fix` | Correção de comportamento | `fix(US-08): evita duplicatas na reexecução` |
| `docs` | Vault, guias e documentação | `docs(EV-S3-01): registra perfil do cadastro` |
| `test` | Testes | `test(US-10): cobre contratos sem órgão` |
| `refactor` | Estrutura interna sem alterar resultado | `refactor(US-09): simplifica tarefas da DAG` |
| `chore` | Manutenção de ferramentas e dependências | `chore(repo): atualiza configuração do editor` |
| `ci` | Workflows e verificações de CI | `ci(US-03): valida mensagens dos commits` |
| `perf` | Desempenho sem mudar a regra de negócio | `perf(US-07): reduz memória na extração` |
| `build` | Empacotamento e construção | `build(repo): fixa imagem do serviço` |
| `revert` | Reversão intencional | `revert(US-08): restaura estratégia anterior de carga` |

Exemplo de corpo para uma mudança que precisa de contexto:

```text
fix(US-08): evita duplicatas na reexecução

Motivo: o mesmo lote podia ser reaplicado.
Mudança: usa a chave confirmada no MERGE.
Validação: repetição do lote preservou contagem e valor.
```

O Git registra autor e data automaticamente. Não inclua senhas, tokens, dados pessoais, payloads ou arquivos brutos em mensagens e corpos. A história principal, testes e evidências também constam no [modelo de PR](../../.github/PULL_REQUEST_TEMPLATE.md). A política de branches e revisão está em [AGENTS.md](../../AGENTS.md) e em [[Backlog e fluxo no Jira]].

## O que o CI verifica

O workflow `.github/workflows/ci_commits.yml` roda em **todo PR para `main`**, sem filtro de caminhos. Ele inspeciona o título do PR e a primeira linha de **todos os commits não merge exclusivos do PR**. Falha se o tipo, escopo, separador `): `, descrição não vazia ou limite de 100 caracteres estiverem fora do padrão. O check não examina commits antigos que já estavam na `main`, e ignora commits de merge gerados pelo Git. Um PR com vários commits deve manter cada mensagem válida; corrigir só o título do PR não corrige um commit inválido.

O workflow produz um status no PR. Para que uma falha **bloqueie o botão de merge**, o administrador deve adicionar o check `Validar mensagens de commits e título do PR` aos status checks obrigatórios da proteção da `main`. A existência do workflow por si só não garante esse bloqueio.

O CI verifica a **forma** da mensagem. Ele não consegue julgar se o verbo descreve fielmente o código, se o escopo é o ID correto, se o commit tem responsabilidade única ou se o corpo relata testes reais. Isso é responsabilidade da revisão humana. Se o projeto usar *squash merge*, mantenha o título do PR no padrão, pois ele pode ser usado como mensagem final.

## Passos antes de abrir PR

1. Atualize a `main`, crie sua branch de papel e faça commits pequenos conforme [AGENTS.md](../../AGENTS.md).
2. Revise `git log -5 --oneline` e `git status -sb` antes do push.
3. Abra o PR com título no mesmo formato e complete [o modelo de PR](../../.github/PULL_REQUEST_TEMPLATE.md).
4. Corrija mensagens inválidas **antes de compartilhar a branch**, quando possível. Depois de compartilhada, combine qualquer correção com os colegas; não reescreva histórico compartilhado nem use `push --force`.
5. Aguarde os checks e a revisão humana antes do merge, conforme [[Backlog e fluxo no Jira#Condições para Done]].

## Situação

Esta convenção está **proposta** neste PR. A adoção como regra da equipe depende da revisão humana. Os critérios automáticos estão implementados no workflow e devem ser observados no próprio PR de introdução. [[US-03 - Monorepo e CI]]
