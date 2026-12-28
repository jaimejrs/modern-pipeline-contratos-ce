"""Mantém uma cópia isolada da main. Nunca executa código da versão baixada."""

import argparse
import fcntl
import os
import re
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from pathlib import Path

RAIZ = Path("/opt/projeto-contratos-prod")
ORIGEM = "https://github.com/jaimejrs/modern-pipeline-contratos-ce.git"
SHA = re.compile("[0-9a-f]{40}")


class Bloqueio(Exception):
    """Apenas códigos fixos podem aparecer no histórico."""


def git(pasta, *args):
    resultado = subprocess.run(
        ["/usr/bin/git", "-c", "core.hooksPath=/dev/null", "-C", pasta, *args],
        env={
            "PATH": "/usr/bin:/bin",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": "/dev/null",
            "LC_ALL": "C",
        },
        check=True,
        timeout=90,
        capture_output=True,
    )
    return resultado.stdout.strip()


def ativo(raiz):
    link = raiz / "atual"
    if not link.is_symlink():
        if link.exists():
            raise Bloqueio("destino_ocupado")
        return None
    caminho = link.readlink()
    if caminho.parent != Path("versoes") or not SHA.fullmatch(caminho.name):
        raise Bloqueio("destino_ocupado")
    return caminho.name


def validar(pasta, sha):
    if pasta.is_symlink() or not pasta.is_dir() or not (pasta / ".git").is_file():
        raise Bloqueio("copia_invalida")
    if git(pasta, "rev-parse", "HEAD") != sha.encode() or git(
        pasta, "status", "--porcelain", "--untracked-files=all", "--ignored"
    ):
        raise Bloqueio("alteracao_local")
    for arquivo in ("README.md", "compose.yaml", "airflow/Dockerfile"):
        if not (pasta / arquivo).is_file() or (pasta / arquivo).is_symlink():
            raise Bloqueio("estrutura_invalida")


def preparar(cache, pasta, sha):
    if not pasta.exists() and not pasta.is_symlink():
        git(cache, "worktree", "add", "--detach", pasta, sha)
    validar(pasta, sha)


def publicar(raiz, sha):
    temporario = raiz / ".proxima"
    if temporario.is_symlink():
        temporario.unlink()
    temporario.symlink_to(Path("versoes") / sha)
    temporario.replace(raiz / "atual")


def executar(raiz, origem, db, acao):
    inicio = time.monotonic()
    cache = raiz / "git"
    versoes = raiz / "versoes"
    pausa = raiz / "pausado"
    remoto = local = pendentes = None
    estado = "falha"
    detalhe = "leitura"
    try:
        local = ativo(raiz)
        if acao == "restaurar":
            ultima = db.execute(
                "SELECT anterior FROM eventos WHERE estado='atualizado' AND servidor=? ORDER BY id DESC LIMIT 1",
                (local,),
            ).fetchone()
            if pausa.exists() or not ultima or not ultima[0]:
                raise Bloqueio("sem_anterior")
            alvo = ultima[0]
            detalhe = "validacao"
            validar(versoes / local, local)
            validar(versoes / alvo, alvo)
            pausa.touch()
            publicar(raiz, alvo)
            estado = "restaurado"
        else:
            detalhe = "consulta"
            if not (cache / "HEAD").is_file():
                git(raiz, "init", "--bare", cache)
            git(
                cache,
                "fetch",
                "--no-tags",
                "--no-recurse-submodules",
                origem,
                "+refs/heads/main:refs/remotes/origin/main",
            )
            remoto = git(cache, "rev-parse", "refs/remotes/origin/main").decode("ascii")
            detalhe = "validacao"
            if local:
                pendentes = int(git(cache, "rev-list", "--count", f"{local}..{remoto}"))
                validar(versoes / local, local)
                if int(git(cache, "rev-list", "--count", f"{remoto}..{local}")):
                    raise Bloqueio("historico_divergente")
            if pausa.exists() and acao != "retomar":
                estado = "pausado"
            elif local == remoto:
                estado = "em_dia"
            else:
                detalhe = "preparacao"
                versoes.mkdir(exist_ok=True)
                preparar(cache, versoes / remoto, remoto)
                detalhe = "publicacao"
                publicar(raiz, remoto)
                estado = "atualizado"
            if acao == "retomar":
                pausa.unlink(missing_ok=True)
        detalhe = None
    except Bloqueio as erro:
        estado = "falha"
        detalhe = str(erro)
    except (subprocess.SubprocessError, OSError, ValueError):
        estado = "falha"
    try:
        servidor = ativo(raiz)
    except (Bloqueio, OSError):
        servidor = None
    if estado == "atualizado":
        pendentes = 0
    duracao = round(time.monotonic() - inicio, 3)
    with db:
        db.execute(
            """INSERT INTO eventos
            (t,estado,anterior,servidor,remoto,pendentes,duracao,detalhe) VALUES (?,?,?,?,?,?,?,?)""",
            (int(time.time()), estado, local, servidor, remoto, pendentes, duracao, detalhe),
        )
        # Manter as duas últimas trocas mesmo quando o projeto ficar meses sem mudanças.
        db.execute(
            """DELETE FROM eventos WHERE t < ? AND id NOT IN
            (SELECT id FROM eventos WHERE estado='atualizado' ORDER BY id DESC LIMIT 2)""",
            (int(time.time()) - 30 * 86400,),
        )
    print(estado, detalhe or "", servidor or "sem_copia", flush=True)
    if estado == "atualizado" and local:
        for pasta in versoes.iterdir():
            if SHA.fullmatch(pasta.name) and pasta.name not in (local, servidor):
                try:
                    validar(pasta, pasta.name)
                    git(cache, "worktree", "remove", pasta)
                except (Bloqueio, subprocess.SubprocessError, OSError):
                    print("Cópia antiga preservada para revisão.", file=sys.stderr)
    return estado


def sincronizar(raiz=RAIZ, origem=ORIGEM, acao="consultar"):
    with (raiz / ".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return "ocupado"
        with closing(sqlite3.connect(raiz / "historico.sqlite")) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS eventos(
                id INTEGER PRIMARY KEY, t INTEGER, estado TEXT, anterior TEXT, servidor TEXT,
                remoto TEXT, pendentes INTEGER, duracao REAL, detalhe TEXT)""")
            return executar(raiz, origem, db, acao)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "acao", nargs="?", default="consultar", choices=["consultar", "restaurar", "retomar"]
    )
    os.umask(0o022)
    sys.exit(int(sincronizar(acao=parser.parse_args().acao) in ("falha", "ocupado")))
