# CLAUDE — Instruções para Claude e Claude Code

Leia e siga integralmente a fonte única de verdade do monorepo e do cofre antes de qualquer ação:

@AGENTS.md
@vault/AGENTS.md

## Guardrails Invioláveis (Resumo Rápido)

1. **Nunca altere** arquivos em `vault/90 Fontes/Originais/**`.
2. **Nunca faça commit nem push direto na `main`** — crie sempre uma branch (`feat/<papel>-<desc>` ou `docs/<papel>-<desc>`) e faça commits semânticos locais; o merge exige revisão humana e CI verde.
3. **Ao criar/editar notas no `/vault`:** use `vault/07 Modelos/`, mantenha `id` e frontmatter válidos (`id`, `tipo`, `estado`, `resumo`, `tags`, `fontes`), **assine obrigatoriamente** (`atualizado_por`: `"DE - Jaime"` / `"DA - Renan"` / `"BI - Felipe"`, `atualizado_em`, `ultimo_resumo`, `apoio_ia: "Claude"`), inicie notas novas com `estado: "rascunho"` ou `"proposto"` e rode `python scripts/validate_vault.py` antes do commit.
4. **Repositório público (zero vazamento):** nunca inclua credenciais, `.env`, URLs assinadas, dados nominais/CPF não mascarado ou dumps brutos da API/S3.
5. **Código limpo e validado:** respeite o limite de **8 GB RAM** do servidor Ubuntu, aplique Clean Code (`ponytail`) e rode os validadores locais aplicáveis antes de concluir.
