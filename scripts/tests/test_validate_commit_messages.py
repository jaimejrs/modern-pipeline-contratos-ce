"""Casos de aceitação do formato de commits e títulos de PR."""

import unittest

from scripts.validate_commit_messages import erro_do_titulo


class ConvencaoDeCommitsTest(unittest.TestCase):
    def test_ids_e_areas_aceitos(self):
        validos = (
            "feat(US-07): adiciona extração paginada da API",
            "docs(EV-S3-01): registra perfil do cadastro",
            "fix(Q-03): corrige largura do código",
            "ci(repo): valida mensagens dos commits",
            "test(IND-02): cobre concentração por órgão",
        )
        for titulo in validos:
            with self.subTest(titulo=titulo):
                self.assertIsNone(erro_do_titulo(titulo))

    def test_formas_invalidas(self):
        invalidos = (
            "Chore/eng configura codeowners",
            "feat: adiciona extração",
            "feat(US-07) adiciona extração",
            "feat(US-07): ",
            "feat(US-01/US-02): altera dois escopos",
            "Feat(US-07): adiciona extração",
            "docs(US-07): adiciona documentação.",
            " docs(US-07): adiciona documentação",
            "docs(US-07): adiciona documentação ",
            "feat(US-07): " + "a" * 90,
        )
        for titulo in invalidos:
            with self.subTest(titulo=titulo):
                self.assertIsNotNone(erro_do_titulo(titulo))


if __name__ == "__main__":
    unittest.main()
