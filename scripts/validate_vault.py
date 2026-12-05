"""Validador determinístico de governança e integridade do /vault e arquivos de LLM.

Usa apenas a biblioteca padrão do Python para rodar rapidamente em CI e localmente.
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ALLOWED_STATES = {
    "documentado",
    "planejado",
    "aberto",
    "orientacao",
    "exemplo-sintetico",
    "rascunho",
    "proposto",
    "aprovado",
    "resolvido",
    "verificado",
}

REQUIRED_FRONTMATTER_KEYS = ("id", "tipo", "estado", "resumo", "tags")

REQUIRED_GOVERNANCE_FILES = (
    "AGENTS.md",
    "CLAUDE.md",
    "vault/AGENTS.md",
    ".aiignore",
    ".claudeignore",
    ".gitignore",
    ".env.example",
)

FORBIDDEN_OBSIDIAN_FILES = {
    "workspace.json",
    "workspace-mobile.json",
    "graph.json",
}

FORBIDDEN_VAULT_SUFFIXES = {".parquet", ".duckdb", ".csv", ".log", ".pem", ".key"}

CPF_PATTERN = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
SHA256_ROW_PATTERN = re.compile(r"^\|\s*(F\d+)\s*\|\s*`([0-9a-f]{64})`\s*\|$")
SOURCE_LINK_PATTERN = re.compile(r"^\|\s*(F\d+)\s*\|\s*\[\[([^|\]]+)")


def parse_frontmatter(text: str) -> dict[str, str] | None:
    """Extrai pares simples chave: valor do bloco YAML inicial da nota."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None

    end_index = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_index = idx
            break
    if end_index is None:
        return None

    fields: dict[str, str] = {}
    for line in lines[1:end_index]:
        if not line or line.startswith((" ", "\t", "-")):
            continue
        if ":" not in line:
            continue
        key, raw_value = line.split(":", 1)
        fields[key.strip()] = raw_value.strip().strip('"').strip("'")
    return fields


def check_governance_files(repo_root: Path) -> list[str]:
    """Verifica presença e referências cruzadas dos arquivos de governança de LLMs."""
    errors: list[str] = []
    for rel_path in REQUIRED_GOVERNANCE_FILES:
        if not (repo_root / rel_path).is_file():
            errors.append(f"Arquivo de governança obrigatório ausente: {rel_path}")

    claude_path = repo_root / "CLAUDE.md"
    if claude_path.is_file():
        claude_text = claude_path.read_text(encoding="utf-8")
        if "@AGENTS.md" not in claude_text or "@vault/AGENTS.md" not in claude_text:
            errors.append("CLAUDE.md deve referenciar @AGENTS.md e @vault/AGENTS.md.")

    vault_agents = repo_root / "vault" / "AGENTS.md"
    if vault_agents.is_file():
        if "../AGENTS.md" not in vault_agents.read_text(encoding="utf-8"):
            errors.append("vault/AGENTS.md deve referenciar ../AGENTS.md.")

    return errors


def check_forbidden_files(vault_root: Path) -> list[str]:
    """Bloqueia arquivos locais do Obsidian e artefatos sensíveis dentro de /vault."""
    errors: list[str] = []
    obsidian_dir = vault_root / ".obsidian"
    if obsidian_dir.is_dir():
        for name in FORBIDDEN_OBSIDIAN_FILES:
            if (obsidian_dir / name).exists():
                errors.append(f"Arquivo local proibido no versionamento: vault/.obsidian/{name}")

    for path in vault_root.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(vault_root.parent).as_posix()
        if path.name == ".env" or (path.name.startswith(".env.") and path.name != ".env.example"):
            errors.append(f"Arquivo de ambiente proibido no vault: {rel}")
        if path.suffix.lower() in FORBIDDEN_VAULT_SUFFIXES:
            errors.append(f"Extensão proibida dentro do vault: {rel}")

    return errors


def sha256_file(path: Path) -> str:
    """Calcula SHA-256 de um arquivo em blocos."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_original_sources_integrity(vault_root: Path) -> list[str]:
    """Confere SHA-256 dos originais em 90 Fontes/Originais contra Fontes do projeto.md."""
    errors: list[str] = []
    index_path = vault_root / "90 Fontes" / "Fontes do projeto.md"
    originals_dir = vault_root / "90 Fontes" / "Originais"

    if not index_path.is_file() or not originals_dir.is_dir():
        return ["Estrutura de fontes primárias ausente em vault/90 Fontes/."]

    source_names: dict[str, str] = {}
    expected_hashes: dict[str, str] = {}

    for line in index_path.read_text(encoding="utf-8").splitlines():
        link_match = SOURCE_LINK_PATTERN.match(line)
        if link_match:
            source_id, target = link_match.groups()
            source_names[source_id] = target.strip().rstrip("\\")
        hash_match = SHA256_ROW_PATTERN.match(line)
        if hash_match:
            source_id, sha_value = hash_match.groups()
            expected_hashes[source_id] = sha_value

    for source_id, expected_sha in expected_hashes.items():
        base_name = source_names.get(source_id)
        if not base_name:
            errors.append(f"Fonte {source_id} com hash registrado, mas sem nome mapeado.")
            continue
        candidates = [
            originals_dir / base_name,
            originals_dir / f"{base_name}.md",
        ]
        target_file = next((c for c in candidates if c.is_file()), None)
        if target_file is None:
            errors.append(f"Arquivo original ausente para {source_id}: {base_name}")
            continue
        actual_sha = sha256_file(target_file)
        if actual_sha != expected_sha:
            errors.append(
                f"Alteração não autorizada detectada em {target_file.name} ({source_id}): "
                f"esperado {expected_sha[:12]}..., obtido {actual_sha[:12]}..."
            )

    return errors


def check_vault_notes(vault_root: Path) -> list[str]:
    """Valida frontmatter obrigatório, unicidade de ID e ausência de CPF exposto."""
    errors: list[str] = []
    seen_ids: dict[str, str] = {}

    for md_path in sorted(vault_root.rglob("*.md")):
        rel_inside = md_path.relative_to(vault_root).as_posix()
        if rel_inside.startswith(("90 Fontes/Originais/", "07 Modelos/")):
            continue

        content = md_path.read_text(encoding="utf-8")
        frontmatter = parse_frontmatter(content)
        rel_display = md_path.relative_to(vault_root.parent).as_posix()

        if frontmatter is None:
            errors.append(f"Frontmatter YAML ausente ou inválido: {rel_display}")
            continue

        for key in REQUIRED_FRONTMATTER_KEYS:
            if key not in frontmatter:
                errors.append(f"Campo obrigatório '{key}' ausente em {rel_display}")

        note_id = frontmatter.get("id", "")
        if not note_id:
            errors.append(f"Campo 'id' vazio em {rel_display}")
        elif note_id in seen_ids:
            errors.append(f"ID duplicado '{note_id}' em {rel_display} e {seen_ids[note_id]}")
        else:
            seen_ids[note_id] = rel_display

        state = frontmatter.get("estado", "")
        if state not in ALLOWED_STATES:
            errors.append(f"Estado inválido '{state}' em {rel_display}")

        if state != "exemplo-sintetico" and CPF_PATTERN.search(content):
            errors.append(f"Possível CPF formatado não mascarado detectado em {rel_display}")

    return errors


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    vault_root = repo_root / "vault"

    if not vault_root.is_dir():
        print("ERRO: diretório vault/ não encontrado na raiz do repositório.", file=sys.stderr)
        return 1

    errors: list[str] = []
    errors.extend(check_governance_files(repo_root))
    errors.extend(check_forbidden_files(vault_root))
    errors.extend(check_original_sources_integrity(vault_root))
    errors.extend(check_vault_notes(vault_root))

    if errors:
        print(f"Falha na validação do vault ({len(errors)} erro(s)):", file=sys.stderr)
        for item in errors:
            print(f" - {item}", file=sys.stderr)
        return 1

    print("OK: governança de LLMs, integridade dos originais e notas do /vault validados.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
