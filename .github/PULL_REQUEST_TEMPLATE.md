<!-- Título do PR: tipo(US-07): descrição ou tipo(repo): descrição. Veja vault/01 Projeto/Padrão de commits e PRs.md. -->

## Resumo da Mudança

- **História / Questão / Indicador relacionado:** (ex.: `US-03`, `Q-06`, `EV-REPO-01`)
- **O que foi alterado:**
- **Como foi testado (comandos e evidências):**

## Checklist Obrigatório (Política de IA — F06, §5)

- [ ] **Commits e título:** Mensagens no formato `tipo(escopo): descrição`, conforme o guia do vault.
- [ ] **Explicabilidade:** Revisei o diff linha a linha e consigo explicar toda a lógica implementada.
- [ ] **Clean Code (`ponytail`):** Código/texto legível, com responsabilidade única, e validadores locais executados (`ruff` / `sqlfluff` / `validate_vault.py`).
- [ ] **Segurança (Repositório Público):** Nenhuma credencial, token, `.env`, URL assinada, CPF não mascarado ou dump bruto foi enviado em prompts ou inserido no PR.
- [ ] **Qualidade e Reconciliação:** Testes automatizados (`dbt build` / `dbt test` / conciliação ou validação do `/vault`) passaram localmente quando aplicável.
- [ ] **Atualização e assinatura do `/vault`:** Decisões, evidências ou notas alteradas no `/vault` foram assinadas no frontmatter (`atualizado_por`, `atualizado_em`, `ultimo_resumo`, `apoio_ia`) e validadas com `python scripts/validate_vault.py`.
