"""Valida títulos de PR e assuntos dos commits exclusivos de um PR."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

TIPOS = "feat|fix|docs|test|refactor|chore|ci|perf|build|revert"
ESCOPO = r"(?:[A-Z]{1,8}-[A-Z0-9]+(?:-[A-Z0-9]+)*|[a-z][a-z0-9-]*)"
PADRAO = re.compile(rf"^(?:{TIPOS})\({ESCOPO}\): \S.*$")


def erro_do_titulo(titulo: str) -> str | None:
    if titulo != titulo.strip():
        return "não pode ter espaços no início ou no fim"
    if len(titulo) > 100:
        return "deve ter no máximo 100 caracteres"
    if titulo.endswith("."):
        return "não deve terminar com ponto"
    if not PADRAO.fullmatch(titulo):
        return "use tipo(US-07): descrição ou tipo(repo): descrição"
    return None


def assuntos_do_pr(base: str) -> list[str]:
    resultado = subprocess.run(
        ["git", "log", "--no-merges", "--format=%s", f"{base}..HEAD"],
        check=True,
        capture_output=True,
        text=True,
    )
    return resultado.stdout.splitlines()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="Ref da branch base, ex.: origin/main")
    args = parser.parse_args()

    problemas = []
    titulo_pr = os.environ.get("PR_TITLE")
    if titulo_pr is not None:
        erro = erro_do_titulo(titulo_pr)
        if erro:
            problemas.append(f"Título do PR: {erro}: {titulo_pr!r}")

    try:
        assuntos = assuntos_do_pr(args.base)
    except subprocess.CalledProcessError as exc:
        print(f"Não foi possível listar os commits do PR: {exc.stderr.strip()}", file=sys.stderr)
        return 2

    for assunto in assuntos:
        erro = erro_do_titulo(assunto)
        if erro:
            problemas.append(f"Commit: {erro}: {assunto!r}")

    if problemas:
        print("Mensagens fora do padrão:\n- " + "\n- ".join(problemas), file=sys.stderr)
        return 1

    print(f"Mensagens válidas: título do PR e {len(assuntos)} commit(s) não merge.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
