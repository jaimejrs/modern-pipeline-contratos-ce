---
id: "AG"
tipo: "instrucao"
estado: "orientacao"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-04"
ultimo_resumo: "Adicionou regra obrigatória de assinatura de alterações no vault"
apoio_ia: "Antigravity"
resumo: "Instruções de navegação, escrita e uso de evidências para assistentes que leem e editam o vault."
tags:
  - "projeto/conecta-bi"
  - "area/ia"
  - "tema/contexto"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[product_backlog_building]]"
  - "[[polotica_e_guia_de_uso_de_ia]]"
---

# AGENTS

Este arquivo orienta o trabalho com a documentação do **Projeto Conecta BI — Inteligência sobre Contratos Públicos** dentro da pasta `vault/` do monorepo `modern-pipeline-contratos-ce`. Quando estiver trabalhando na raiz do monorepo, siga também as regras globais de código e Git em `../AGENTS.md` (e `../CLAUDE.md` no Claude Code).

Para uma ferramenta que abre arquivos pelo caminho, comece por `06 Contexto e IA/Contexto essencial.md`, depois abra o conjunto da tabela. Os caminhos abaixo são relativos à pasta `vault/`. Num chat sem acesso a arquivos (ex.: ChatGPT Web), use a seção **Para enviar à IA** da ficha de contexto e inclua o trecho da fonte.

| Pergunta ou tarefa | Abrir depois do contexto essencial |
| --- | --- |
| Ingestão, Bronze, MinIO, operação ou CI/CD | `06 Contexto e IA/CTX-01 - Engenharia e operação.md` |
| Modelagem, histórico, junção, testes e reconciliação | `06 Contexto e IA/CTX-02 - Modelagem e qualidade.md` |
| Indicador, filtro, janela, DAX ou Power BI | `06 Contexto e IA/CTX-03 - Indicadores e Power BI.md` |
| Prioridade, sprint, aceite, entrega e review | `06 Contexto e IA/CTX-04 - Planejamento e entrega.md` |

## Como responder

1. Recupere a história ou o indicador pelo ID. Leia a fonte primária indicada, com a página do PDF ou a seção do Markdown. O texto do PDF está em `90 Fontes/Enunciado pesquisável.md`.
2. Use o enunciado para requisitos da mentoria, o PBB e o cronograma para escopo por sprint, a arquitetura e o guia de infraestrutura para o desenho técnico, e a política de IA para uso de dados e revisão. Em caso de divergência, cite os dois registros e a questão de decisão.
3. Informe o que o documento estabelece, o que continua aberto e o teste que resolveria a dúvida. Confirme execução com registro de evidência, versão, data e resultado. Uma data do cronograma, um exemplo ou uma sugestão de IA não comprova conclusão.
4. Cite a procedência de cada regra relevante. Exemplo de referência legível por qualquer leitor: “Caso da mentoria, p. 3, §6” ou “PBB, Sprint 2, US-10”. Mantenha o ID quando renomear uma nota.
5. Em trabalho técnico, use a revisão de legibilidade `ponytail` prevista pela política, revisão humana linha a linha, validações locais, CI e conciliação aplicáveis. No contexto, forneça esquema, erro saneado e, se necessário, de três a cinco linhas sintéticas ou saneadas. Mantenha credenciais, URLs assinadas, dumps, logs brutos, arquivos de ambiente e datasets fora da conversa, do repositório público e da indexação.

## Como editar o vault (obrigatório para LLMs)

1. **Nunca altere** `90 Fontes/Originais/**` (bytes originais com SHA-256 em [[Fontes do projeto]]).
2. **Crie novas notas** usando os modelos em `07 Modelos/` e salve decisões, evidências e sessões como arquivos individuais em `05 Decisões e evidências/` para evitar conflitos de merge.
3. **Preserve o frontmatter e assine toda alteração:** mantenha `id`, `tipo`, `estado`, `resumo`, `tags`, `fontes` e atualize obrigatoriamente `atualizado_por` (`"DE - Jaime"`, `"DA - Renan"` ou `"BI - Felipe"`), `atualizado_em` (`YYYY-MM-DD`), `ultimo_resumo` (1 linha do que mudou) e `apoio_ia` (`"Claude"`, `"ChatGPT"`, `"Nenhum"`, etc.). Todo registro novo criado por IA deve iniciar em `estado: "rascunho"` ou `"proposto"`; somente revisão humana explícita com nome e data promove para `"aprovado"`, `"resolvido"` ou `"verificado"`.
4. **Atualize os vínculos** na história (`US-XX`), questão (`Q-XX`) ou [[Registro de decisões e evidências]] e rode `python scripts/validate_vault.py` na raiz do monorepo antes de commitar. Confira as últimas edições na aba **Últimas atualizações** de [[Painel do projeto.base|Painel do projeto]].
5. **Fluxo Git:** crie branch própria (`docs/<papel>-<assunto>` ou `feat/<papel>-<assunto>`) e faça commits semânticos locais; **nunca** commite direto na `main` nem execute `git push --force`.

Se um leitor de Markdown exibir uma transclusão como texto, abra o arquivo e a seção apontados. A resolução de links e a ingestão dos anexos variam conforme a ferramenta. Para encerrar uma sessão, grave decisões, evidências e questões novas nos registros apropriados. [[Registro de decisões e evidências]] · [[Modelo - Sessão e passagem de contexto]] · [[polotica_e_guia_de_uso_de_ia|Política de uso de IA]]
