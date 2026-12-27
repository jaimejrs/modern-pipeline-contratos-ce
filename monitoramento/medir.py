#!/usr/bin/python3 -I
"""Registra uma execução no host ou dentro do scheduler sem enviar o comando ou seus logs."""

import argparse
import http.client
import json
import socket
import subprocess
import sys

SOCKET = "/run/conecta-monitor/painel.sock"
# O processo que mede precisa estar no mesmo ambiente da carga, inclusive no Docker.
MEDICAO = """
import json, resource, subprocess, sys, time
inicio = time.monotonic()
rc = subprocess.call(sys.argv[1:])
r = resource.getrusage(resource.RUSAGE_CHILDREN)
codigo = rc if rc >= 0 else 128 - rc
dados = [round(time.monotonic()-inicio, 3), round(r.ru_maxrss/1024, 2),
         round(r.ru_utime + r.ru_stime, 3), codigo]
print('\\x1eCONECTA' + json.dumps(dados), file=sys.stderr, flush=True)
sys.exit(codigo)
"""


def executar(comando, scheduler):
    prefixo = (
        ["sudo", "docker", "compose", "exec", "-T", "airflow-scheduler", "python"]
        if scheduler
        else [sys.executable]
    )
    proc = subprocess.Popen([*prefixo, "-I", "-c", MEDICAO, *comando], stderr=subprocess.PIPE)
    # Preserva stdin e stdout. Apenas o rodapé numérico é consumido do stderr.
    fim = b""
    with proc.stderr:
        while bloco := proc.stderr.read1(8192):
            fim += bloco
            sys.stderr.buffer.write(fim[:-256])
            fim = fim[-256:]
    codigo = proc.wait()
    texto, marca, dados = fim.rpartition(b"\x1eCONECTA")
    sys.stderr.buffer.write(texto if marca else fim)
    if marca:
        try:
            return codigo, json.loads(dados)
        except ValueError:
            pass
    return codigo, None


def enviar(dados):
    with socket.socket(socket.AF_UNIX) as s:
        s.settimeout(4)
        s.connect(SOCKET)
        conn = http.client.HTTPConnection("localhost")
        conn.sock = s
        conn.request("POST", "/execucao", json.dumps(dados), {"Content-Type": "application/json"})
        if conn.getresponse().status != 200:
            raise OSError("sem autorização")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scheduler", action="store_true")
    p.add_argument(
        "--carga", choices=["raw", "bronze", "silver", "gold", "teste", "outra"], default="outra"
    )
    p.add_argument("--dbt", type=int, help="threads do dbt declaradas")
    p.add_argument("--duckdb", type=int, help="threads internas declaradas")
    p.add_argument("--limite-mib", type=int, help="limite declarado, em MiB")
    p.add_argument("programa", choices=["dbt", "duckdb", "delta", "ingestao"])
    p.add_argument("comando", nargs=argparse.REMAINDER)
    a = p.parse_args()
    if not a.comando:
        p.error("use programa -- comando [argumentos]")
    if any(n is not None and not 0 < n <= 1048576 for n in (a.dbt, a.duckdb, a.limite_mib)):
        p.error("metadados fora do intervalo")
    codigo, dados = executar(a.comando, a.scheduler)
    nome = {"dbt": "dbt", "duckdb": "DuckDB", "delta": "Delta", "ingestao": "ingestão"}[a.programa]
    if dados is not None:
        try:
            enviar(
                [
                    nome,
                    "scheduler" if a.scheduler else "Ubuntu",
                    a.carga,
                    a.dbt,
                    a.duckdb,
                    a.limite_mib,
                    *dados,
                ]
            )
            return codigo
        except (OSError, http.client.HTTPException):
            pass
    print("Telemetria indisponível. Resultado do comando preservado.", file=sys.stderr)
    return codigo if codigo >= 0 else 128 - codigo


if __name__ == "__main__":
    sys.exit(main())
