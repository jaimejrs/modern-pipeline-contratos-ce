"""API local por socket Unix. O UID da conexão determina o que pode ser lido."""

import json
import math
import os
import pwd
import shutil
import socket
import socketserver
import sqlite3
import struct
import sys
import tempfile
import threading
import time
from contextlib import closing
from http.server import BaseHTTPRequestHandler
from pathlib import Path

if __package__:
    from . import coletor
else:
    import coletor

BASE = Path(__file__).resolve().parent
SOCKET = Path("/run/conecta-monitor/painel.sock")
BANCO = Path("/var/lib/conecta-monitor/metricas.sqlite")
HISTORICO = Path("/opt/projeto-contratos-prod/historico.sqlite")
JANELAS = {"/api/" + str(n): n for n in (15, 60, 360, 1440, 10080)}


def sincronizacao(minutos):
    """Consulta independente e somente leitura. O monitor também funciona sem o timer."""
    if not HISTORICO.is_file():
        return None
    try:
        with closing(sqlite3.connect(HISTORICO.as_uri() + "?mode=ro", uri=True, timeout=0.25)) as db:
            db.row_factory = sqlite3.Row
            db.execute("BEGIN")
            ultimo = db.execute("SELECT * FROM eventos ORDER BY id DESC LIMIT 1").fetchone()
            mudanca = db.execute("""SELECT t FROM eventos WHERE estado IN ('atualizado','restaurado')
                ORDER BY id DESC LIMIT 1""").fetchone()
            eventos = db.execute(
                """SELECT * FROM eventos WHERE t >= ? ORDER BY id DESC""",
                (int(time.time()) - minutos * 60,),
            )
            return {
                "ultimo": dict(ultimo) if ultimo else None,
                "mudanca": mudanca[0] if mudanca else None,
                "eventos": [dict(e) for e in eventos],
            }
    except sqlite3.Error:
        return {"erro": True}


def registrar(db, usuario, dados):
    if not isinstance(dados, list) or len(dados) != 10:
        raise ValueError
    programa, ambiente, carga, dbt, duckdb, limite, tempo, rss, cpu, codigo = dados
    if programa not in ("dbt", "DuckDB", "Delta", "ingestão") or ambiente not in ("Ubuntu", "scheduler"):
        raise ValueError
    if carga not in ("raw", "bronze", "silver", "gold", "teste", "outra"):
        raise ValueError
    for valor in (dbt, duckdb, limite):
        if valor is not None and (type(valor) is not int or not 0 < valor <= 1048576):
            raise ValueError
    for valor in (tempo, rss, cpu):
        if type(valor) not in (int, float) or not 0 <= valor < 1e9 or not math.isfinite(valor):
            raise ValueError
    if type(codigo) is not int or not 0 <= codigo <= 255:
        raise ValueError
    with db:
        db.execute(
            "INSERT INTO execucoes VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (int(time.time()), usuario, *dados)
        )


class Pedido(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Sem cabeçalhos, caminhos ou conteúdo do cliente no journal.

    def autorizado(self):
        _, uid, _ = struct.unpack(
            "iII", self.connection.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)
        )
        self.usuario = self.server.contas.get(uid)
        self.admin = self.usuario == self.server.admin
        host = self.headers.get("Host", "").split(":")[0]
        origem = self.headers.get("Sec-Fetch-Site", "none")
        if self.usuario and host in ("localhost", "127.0.0.1") and origem in ("none", "same-origin"):
            return True
        self.send_error(403)
        return False

    def cabecalho(self, tipo, tamanho):
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(tamanho))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; connect-src 'self'; "
            "style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'",
        )
        self.end_headers()

    def do_GET(self):
        if not self.autorizado():
            return
        if self.path == "/":
            dados = (BASE / "index.html").read_bytes()
            tipo = "text/html; charset=utf-8"
        elif self.path in JANELAS:
            with closing(sqlite3.connect(BANCO)) as db:
                db.row_factory = sqlite3.Row
                db.execute("BEGIN")
                resumo = coletor.painel(db, JANELAS[self.path], self.usuario, self.admin)
            resumo["sincronizacao"] = sincronizacao(JANELAS[self.path])
            dados, tipo = json.dumps(resumo).encode(), "application/json"
        elif self.path == "/snapshot" and self.admin:
            return self.exportar()
        else:
            return self.send_error(404)
        self.cabecalho(tipo, len(dados))
        self.wfile.write(dados)

    def exportar(self):
        # Uma cópia SQLite consistente para o Metabase. Nunca copiar o arquivo WAL em uso.
        with tempfile.TemporaryDirectory(dir=BANCO.parent) as pasta:
            destino = Path(pasta) / "copia.sqlite"
            with closing(sqlite3.connect(BANCO)) as origem, closing(sqlite3.connect(destino)) as db:
                origem.backup(db, pages=256)
                db.execute("PRAGMA journal_mode=DELETE")
                db.execute("VACUUM")
            self.cabecalho("application/octet-stream", destino.stat().st_size)
            with destino.open("rb") as f:
                shutil.copyfileobj(f, self.wfile)

    def do_POST(self):
        if not self.autorizado():
            return
        if self.path != "/execucao" or self.headers.get("Content-Type") != "application/json":
            return self.send_error(400)
        try:
            tam = int(self.headers["Content-Length"])
            if not 0 < tam <= 512:
                raise ValueError
            with closing(sqlite3.connect(BANCO)) as db:
                registrar(db, self.usuario, json.loads(self.rfile.read(tam)))
        except (ValueError, TypeError, RecursionError):
            return self.send_error(400)
        self.cabecalho("text/plain", 0)


class Servidor(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True

    def get_request(self):
        conn, addr = super().get_request()
        conn.settimeout(10)
        return conn, addr


def iniciar(nomes):
    admin = nomes[0]
    contas = {pwd.getpwnam(nome).pw_uid: nome for nome in nomes}
    SOCKET.unlink(missing_ok=True)
    with closing(coletor.banco(BANCO)) as db, Servidor(str(SOCKET), Pedido) as servidor:
        servidor.admin, servidor.contas = admin, contas
        anterior = {}
        coletor.amostrar(db, contas, anterior)
        SOCKET.chmod(0o666)  # Apenas UIDs autorizados passam por SO_PEERCRED.
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        while True:
            time.sleep(coletor.INTERVALO)
            coletor.amostrar(db, contas, anterior)


if __name__ == "__main__":
    os.umask(0o077)
    iniciar(sys.argv[1:])
