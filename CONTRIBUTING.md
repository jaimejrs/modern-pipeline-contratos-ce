# Guia de Contribuição, Obsidian e Governança de IA

Este documento centraliza o fluxo colaborativo do repositório `modern-pipeline-contratos-ce`, a configuração do cofre Obsidian em `/vault` e as regras para uso de agentes de IA.

## Configuração local e Obsidian (`/vault`)

1. **Clonar o repositório:**
   ```bash
   git clone https://github.com/jaimejrs/modern-pipeline-contratos-ce.git
   cd modern-pipeline-contratos-ce
   ```
2. **Abrir a documentação no Obsidian:**
   - No Obsidian, escolha **Abrir pasta como cofre** (*Open folder as vault*) e selecione exclusivamente a subpasta `modern-pipeline-contratos-ce/vault`.
   - Ative os plugins nativos: **Bases**, **Busca**, **Backlinks** e **Modelos** (pasta `07 Modelos`).
   - Consulte `vault/00 - Comece aqui.md` para navegar pelas decisões e evidências.
3. **Configurar variáveis locais:**
   - Copie `.env.example` para `.env` e preencha apenas localmente. Nunca versione `.env` nem dados brutos.
4. **Validar alterações no `/vault` antes de abrir PR:**
   ```bash
   python scripts/validate_vault.py
   ```

## Fluxo de Branches, Commits e Pull Requests

- **Branch `main` protegida:** toda mudança entra via Pull Request com **1 aprovação humana** e checks de CI verdes.
- **Mensagens de commits e títulos de PR:** siga o [Padrão de commits e PRs](<vault/01 Projeto/Padrão de commits e PRs.md>); o workflow [`.github/workflows/ci_commits.yml`](.github/workflows/ci_commits.yml) valida o formato nos PRs para `main` (`tipo(escopo): descrição`, sem ponto final).
- **Padrão de branches:** `feat/eng-...`, `feat/dados-...`, `feat/bi-...` ou `fix/<papel>-...` (código) e `docs/<papel>-...` (documentação/vault).

## Governança de Agentes de IA (Claude e ChatGPT/Codex)

- A fonte única de verdade para agentes com acesso ao repositório está em [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md) e [`vault/AGENTS.md`](vault/AGENTS.md).
- Agentes podem criar branches e commits locais, devem rodar as validações aplicáveis (`ruff`, `unittest`, `validate_vault.py`) e manter notas do `/vault` em `estado: "rascunho"` ou `"proposto"` para revisão humana no PR.
- No ChatGPT Web, utilize os blocos **Para enviar à IA** em `vault/06 Contexto e IA/`.
- Nunca grave credenciais, tokens, `.env`, URLs assinadas, dumps brutos ou dados pessoais nominais em código, commits ou notas.
