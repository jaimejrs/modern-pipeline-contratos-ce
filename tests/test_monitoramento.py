"""Testes sem Docker, rede externa, segredos ou dados reais."""

import http.client
import json
import os
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

if sys.platform != "linux":
    raise unittest.SkipTest("Telemetria específica do Linux")

from monitoramento import coletor, medir, metabase, painel


def evento(codigo=0):
    return ["dbt", "Ubuntu", "silver", 1, 2, 2048, 3.4, 501.2, 2.1, codigo]


class Coleta(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pasta = Path(temp.name)
        self.db = coletor.banco(self.pasta / "t.sqlite")
        self.addCleanup(self.db.close)

    def test_cpu_memoria_oom_reinicio(self):
        pasta = self.pasta
        (pasta / "memory.current").write_text(str(20 * coletor.MIB))
        (pasta / "memory.max").write_text("max")
        (pasta / "cpu.stat").write_text("usage_usec 1500\n")
        (pasta / "memory.events").write_text("oom_kill 3")
        v, anterior = coletor.recurso(pasta, "ativo", None, 1)
        self.assertEqual(v, ("ativo", 20, None, None, None, None))
        (pasta / "cpu.stat").write_text("usage_usec 1001500")
        (pasta / "memory.events").write_text("oom_kill 4")
        with patch("os.cpu_count", return_value=2):
            v, anterior = coletor.recurso(pasta, "ativo", anterior, 2)
        self.assertEqual(v[-2:], (50, 1))
        (pasta / "cpu.stat").write_text("usage_usec 1")
        (pasta / "memory.events").write_text("oom_kill 0")
        v, _ = coletor.recurso(pasta, "ativo", anterior, 3)
        self.assertEqual(v[-2:], (None, None))

    def test_inventario_valido_ou_vencido(self):
        arq = self.pasta / "inventario"
        ident = "a" * 64
        arq.write_text(
            f"{ident} minio running Up 20 minutes (healthy)\n"
            f"{ident} postgres exited Exited (1)\n../x airflow-scheduler running Up\n"
            f"{ident} outro running Up"
        )
        self.assertEqual(
            coletor.inventario(arq), {"minio": (ident, "saudável"), "postgres": (ident, "parado")}
        )
        os.utime(arq, (1, 1))
        self.assertEqual(coletor.inventario(arq), {})

    def test_amostra_pico_retencao(self):
        with patch("time.time", return_value=1):
            coletor.amostrar(self.db, {1: "u1"}, {})
            painel.registrar(self.db, "u1", evento())
        coletor.amostrar(self.db, {1: "u1"}, {})
        for nome in ["servidor", "recursos", "execucoes"]:
            self.assertEqual(self.db.execute(f"SELECT count(*) FROM {nome} WHERE t=1").fetchone()[0], 0)
        self.assertGreater(self.db.execute("SELECT total FROM servidor").fetchone()[0], 0)
        self.db.execute("UPDATE servidor SET t=10000, disponivel=1200, cpu=44, oom=1")
        self.db.execute("INSERT INTO servidor VALUES (10010,7100,1024,4000,0,5000,500,2,NULL,0)")
        with patch("time.time", return_value=10015):
            serie = coletor.painel(self.db, 1440, "u1", False)["serie"]
        self.assertEqual(
            (len(serie), serie[0]["disponivel"], serie[0]["cpu"], serie[0]["oom"]), (1, 1024, 44, 1)
        )

    def test_rejeita_etiquetas_e_metricas_invalidas(self):
        for pos, valor in [
            (0, "outro"),
            (1, "u1"),
            (2, "SQL"),
            (3, True),
            (6, -1),
            (7, float("nan")),
            (9, 300),
        ]:
            e = evento()
            e[pos] = valor
            with self.assertRaises(ValueError):
                painel.registrar(self.db, "u1", e)

    def test_sql_metabase_e_colecao_ocupada(self):
        coletor.amostrar(self.db, {1: "u1"}, {})
        painel.registrar(self.db, "u1", evento())
        painel.registrar(self.db, "u1", evento(1))
        for *_, sql in metabase.CARTOES:
            self.assertTrue(self.db.execute(sql).fetchall())
        self.assertEqual(tuple(self.db.execute(sql).fetchone())[-4:], (2, 1, 3.4, 501.2))

        def consulta(metodo, caminho):
            self.assertEqual(metodo, "GET")
            return {"engine": "sqlite", "total": 1, "data": [{}]}

        with self.assertRaises(SystemExit):
            metabase.publicar(consulta, 1, 1)


class Acesso(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        pasta = Path(temp.name)
        self.banco = pasta / "t.sqlite"
        self.sock = str(pasta / "painel.sock")
        for modulo, campo, valor in [(painel, "BANCO", self.banco), (medir, "SOCKET", self.sock)]:
            p = patch.object(modulo, campo, valor)
            p.start()
            self.addCleanup(p.stop)
        with closing(coletor.banco(self.banco)) as db:
            coletor.amostrar(db, {1: "u1", 2: "u2"}, {})
            painel.registrar(db, "u2", evento())
        self.srv = painel.Servidor(self.sock, painel.Pedido)
        self.srv.contas = {os.getuid(): "u1"}
        self.srv.admin = "u2"
        threading.Thread(
            target=self.srv.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True
        ).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def get(self, path, host="localhost"):
        with closing(http.client.HTTPConnection(host)) as conn:
            conn.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            conn.sock.settimeout(5)
            conn.sock.connect(self.sock)
            conn.request("GET", path)
            resposta = conn.getresponse()
            return resposta.status, resposta.read()

    def test_perfil_proprio_e_admin(self):
        medir.enviar(evento(1))
        status, corpo = self.get("/api/60")
        self.assertEqual(status, 200)
        self.assertNotIn(b"u2", corpo)
        dados = json.loads(corpo)
        self.assertFalse(dados["admin"])
        self.assertEqual(dados["execucoes"][0]["usuario"], "u1")
        self.assertEqual(self.get("/snapshot")[0], 404)
        self.srv.admin = "u1"
        self.assertEqual(len(json.loads(self.get("/api/60")[1])["execucoes"]), 2)

    def test_bloqueia_origem_rotas_e_uid(self):
        self.assertEqual(self.get("/", "outro.invalid")[0], 403)
        self.assertEqual(self.get("/api/60?usuario=u2")[0], 404)
        self.srv.contas = {}
        self.assertEqual(self.get("/api/60")[0], 403)

    def test_snapshot_com_atualizacao_local(self):
        self.srv.admin = "u1"
        pasta = self.banco.parent

        def baixar(cmd, check, stdout):
            status, corpo = self.get("/snapshot")
            self.assertEqual(status, 200)
            stdout.write(corpo)

        with patch("subprocess.run", side_effect=baixar):
            metabase.atualizar(pasta)
            medir.enviar(evento())
            metabase.atualizar(pasta)
        with closing(sqlite3.connect(pasta / metabase.ARQUIVO)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM execucoes").fetchone()[0], 2)

    def test_medicao_preserva_entrada_saida_e_erro(self):
        comando = [
            sys.executable,
            "-c",
            "from monitoramento import medir; import sys; medir.SOCKET=sys.argv.pop(1); sys.exit(medir.main())",
            self.sock,
            "--duckdb",
            "2",
            "duckdb",
            "--",
            sys.executable,
            "-",
        ]
        codigo = b"import sys; print('ok'); print('privado',file=sys.stderr); sys.exit(7)"
        p = subprocess.run(comando, input=codigo, capture_output=True, timeout=10, check=False)
        self.assertEqual((p.returncode, p.stdout, p.stderr), (7, b"ok\n", b"privado\n"))
        dados = self.get("/api/60")[1]
        self.assertNotIn(b"privado", dados)
        registro = json.loads(dados)["execucoes"][0]
        self.assertEqual((registro["programa"], registro["duckdb"], registro["saida"]), ("DuckDB", 2, 7))
        self.assertGreater(registro["rss"], 0)


if __name__ == "__main__":
    unittest.main()
