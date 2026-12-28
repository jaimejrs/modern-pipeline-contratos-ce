"""Exercita fetch, cópias, restauração e leitura do painel sem servidor externo."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

if sys.platform != "linux":
    raise unittest.SkipTest("Serviço específico do Ubuntu")

from monitoramento import painel
from sincronizacao import sincronizar as sync


class Sincronizacao(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.origem = Path(tmp.name) / "fonte"
        self.raiz = Path(tmp.name) / "isolado"
        self.origem.mkdir()
        self.raiz.mkdir()
        self.link = self.raiz / "atual"
        self.git("init", "-b", "main")
        for nome in ("compose.yaml", "airflow/Dockerfile"):
            arquivo = self.origem / nome
            arquivo.parent.mkdir(exist_ok=True)
            arquivo.write_text("teste")
        self.primeiro = self.commit("primeiro")
        p = patch.object(painel, "HISTORICO", self.raiz / "historico.sqlite")
        p.start()
        self.addCleanup(p.stop)

    def git(self, *args):
        return subprocess.run(
            [
                "git",
                "-c",
                "user.email=local@example.invalid",
                "-c",
                "user.name=Teste",
                "-C",
                self.origem,
                *args,
            ],
            capture_output=True,
            check=True,
            text=True,
        ).stdout.strip()

    def commit(self, texto):
        (self.origem / "README.md").write_text(texto)
        self.git("add", ".")
        self.git("commit", "-m", texto)
        return self.git("rev-parse", "HEAD")

    def rodar(self, esperado, acao="consultar"):
        self.assertEqual(sync.sincronizar(self.raiz, self.origem, acao), esperado)
        evento = painel.sincronizacao(60)["ultimo"]
        self.assertEqual(evento["estado"], esperado)
        return evento

    def test_atualizacao_repeticao_e_retencao(self):
        self.assertIsNone(painel.sincronizacao(60))
        self.assertEqual(self.rodar("atualizado")["servidor"], self.primeiro)
        self.assertEqual(self.rodar("em_dia")["pendentes"], 0)
        self.commit("segunda")
        self.rodar("atualizado")
        terceira = self.commit("terceira")
        self.assertEqual(self.rodar("atualizado")["servidor"], terceira)
        self.assertEqual(len(list((self.raiz / "versoes").iterdir())), 2)
        self.assertEqual((self.link / "README.md").read_text(), "terceira")
        self.assertEqual(len(painel.sincronizacao(60)["eventos"]), 4)

    def test_retorno_pausa_retomada(self):
        self.rodar("atualizado")
        self.commit("segunda")
        self.rodar("atualizado")
        self.assertEqual(self.rodar("restaurado", "restaurar")["servidor"], self.primeiro)
        terceira = self.commit("terceira")
        self.assertEqual(self.rodar("pausado")["pendentes"], 2)
        self.assertEqual((self.link / "README.md").read_text(), "primeiro")
        self.assertEqual(self.rodar("atualizado", "retomar")["servidor"], terceira)
        self.rodar("em_dia")

    def test_falha_na_rede_e_versao_incompleta(self):
        self.rodar("atualizado")
        (self.origem / "compose.yaml").unlink()
        self.commit("incompleta")
        self.assertEqual(self.rodar("falha")["detalhe"], "estrutura_invalida")
        self.origem.rename(self.raiz / "offline")
        evento = self.rodar("falha")
        self.assertEqual(evento["detalhe"], "consulta")
        self.assertIsNone(evento["remoto"])
        self.assertEqual(evento["servidor"], self.primeiro)
        self.assertEqual((self.link / "README.md").read_text(), "primeiro")

    def test_alteracao_local_inclui_ignorados(self):
        (self.origem / ".gitignore").write_text("local.txt")
        self.commit("com ignore")
        self.rodar("atualizado")
        self.commit("nova")
        (self.link / "local.txt").write_text("teste")
        self.assertEqual(self.rodar("falha")["detalhe"], "alteracao_local")
        self.assertEqual((self.link / "local.txt").read_text(), "teste")

    def test_divergencia_na_main(self):
        self.rodar("atualizado")
        self.git("switch", "--orphan", "outra")
        self.commit("outra história")
        self.git("branch", "-M", "main")
        self.assertEqual(self.rodar("falha")["detalhe"], "historico_divergente")
        self.assertEqual(self.link.resolve().name, self.primeiro)

    def test_sem_sobreposicao(self):
        with (self.raiz / ".lock").open("w") as arquivo:
            sync.fcntl.flock(arquivo, sync.fcntl.LOCK_EX)
            self.assertEqual(sync.sincronizar(self.raiz, self.origem), "ocupado")
        self.assertFalse(self.link.exists())

    def test_destino_existente(self):
        self.link.mkdir()
        self.assertEqual(self.rodar("falha")["detalhe"], "destino_ocupado")
        self.assertFalse(self.link.is_symlink())
