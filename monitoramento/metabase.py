"""No computador do administrador, atualiza o SQLite ou provisiona um painel privado."""

import argparse
import getpass
import http.client
import json
import os
import sqlite3
import subprocess
import tempfile
from contextlib import closing
from pathlib import Path

PASTA = Path.home() / ".conecta-bi"
ARQUIVO = "monitor.sqlite"
ID_APLICATIVO = 1128417613
ULTIMO = "(SELECT MAX(t) FROM servidor)"
DIA = f"t > {ULTIMO} - 86400"
# Nome, visualização, posição na grade de 24 colunas, consulta.
CARTOES = [
    (
        "RAM disponível • GiB",
        "scalar",
        (0, 0, 6, 3),
        f"SELECT ROUND(disponivel/1024,2) AS GiB FROM servidor WHERE t={ULTIMO}",
    ),
    ("CPU • %", "scalar", (6, 0, 6, 3), f"SELECT cpu FROM servidor WHERE t={ULTIMO}"),
    (
        "Swap • MiB",
        "scalar",
        (12, 0, 6, 3),
        f"SELECT ROUND(swap,1) AS MiB FROM servidor WHERE t={ULTIMO}",
    ),
    (
        "Disco livre • GiB",
        "scalar",
        (18, 0, 6, 3),
        f"SELECT ROUND(disco_livre/1024,1) AS GiB FROM servidor WHERE t={ULTIMO}",
    ),
    (
        "Memória • picos por 5 min em MiB",
        "line",
        (0, 3, 14, 6),
        f"""SELECT strftime('%d/%m %H:%M',t/300*300,'unixepoch','-3 hours') AS hora,
            ROUND(MAX(total-disponivel)) AS RAM, ROUND(MAX(swap)) AS Swap
         FROM servidor WHERE {DIA} GROUP BY t/300 ORDER BY MIN(t)""",
    ),
    (
        "Pico de RAM por serviço • MiB",
        "bar",
        (14, 3, 10, 6),
        f"""SELECT nome, ROUND(MAX(ram)) AS MiB FROM recursos
         WHERE tipo='servico' AND {DIA} GROUP BY nome ORDER BY MiB DESC""",
    ),
    (
        "Sessões Linux • pico por conta",
        "table",
        (0, 9, 12, 5),
        f"""SELECT nome AS conta, ROUND(MAX(ram)) AS ram_mib, MAX(cpu) AS cpu_pct,
             ROUND(MAX(swap)) AS swap_mib, SUM(oom) AS oom
         FROM recursos WHERE tipo='usuario' AND {DIA} GROUP BY nome ORDER BY ram_mib DESC""",
    ),
    (
        "Coleta • horário de Brasília",
        "table",
        (12, 9, 12, 5),
        f"""SELECT datetime(MAX(t),'unixepoch','-3 hours') AS leitura,
         COUNT(*) AS coletas, ROUND(MIN(disponivel)) AS min_mib,
         MAX(pressao) AS psi_pct, SUM(oom) AS oom FROM servidor WHERE {DIA}""",
    ),
    (
        "Execuções • parâmetros declarados por usuário",
        "table",
        (0, 14, 24, 7),
        f"""SELECT usuario, programa, carga, ambiente, dbt, duckdb, limite_mib, COUNT(*) AS total,
             SUM(saida<>0) AS falhas, ROUND(AVG(CASE WHEN saida=0 THEN duracao END),2) AS media_ok_s,
             ROUND(MAX(rss),1) AS pico_rss_mib
         FROM execucoes WHERE {DIA}
         GROUP BY usuario, programa, carga, ambiente, dbt, duckdb, limite_mib ORDER BY pico_rss_mib DESC""",
    ),
]


def atualizar(pasta=PASTA):
    pasta.mkdir(mode=0o700, parents=True, exist_ok=True)
    destino = pasta / ARQUIVO
    with tempfile.TemporaryDirectory(dir=pasta) as temp:
        copia = Path(temp) / "copia.sqlite"
        with copia.open("wb") as arquivo:
            subprocess.run(
                [
                    "ssh",
                    "-T",
                    "jaime@conecta-bi",
                    "curl",
                    "-fsS",
                    "--unix-socket",
                    "/run/conecta-monitor/painel.sock",
                    "http://localhost/snapshot",
                ],
                check=True,
                stdout=arquivo,
            )
        with closing(sqlite3.connect(copia)) as origem:
            if origem.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise SystemExit("Cópia inconsistente.")
            for *_, sql in CARTOES:
                origem.execute(sql).fetchall()
            with closing(sqlite3.connect(destino)) as db:
                app_id = db.execute("PRAGMA application_id").fetchone()[0]
                if app_id != ID_APLICATIVO and (
                    app_id or db.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone()
                ):
                    raise SystemExit("O arquivo de destino já existe e não pertence ao monitor.")
                origem.execute(f"PRAGMA application_id={ID_APLICATIVO}")
                origem.backup(db)
    print("SQLite atualizado em", destino)


def publicar(api, banco, colecao):
    if api("GET", f"/database/{banco}").get("engine") != "sqlite":
        raise SystemExit("Selecione a fonte SQLite do monitor.")
    itens = api("GET", f"/collection/{colecao}/items")
    if itens.get("total") != 0 or itens.get("data") != []:
        raise SystemExit("Use uma coleção privada vazia. Nenhum cartão alterado.")
    cartoes = []
    for i, (nome, visual, (x, y, w, h), sql) in enumerate(CARTOES, start=1):
        pergunta = api(
            "POST",
            "/card",
            {
                "name": nome,
                "collection_id": colecao,
                "type": "question",
                "display": visual,
                "visualization_settings": {"graph.y_axis.auto_split": False} if visual == "line" else {},
                "dataset_query": {"database": banco, "type": "native", "native": {"query": sql}},
            },
        )
        cartoes.append(
            {"id": -i, "card_id": pergunta["id"], "col": x, "row": y, "size_x": w, "size_y": h}
        )
    painel = api(
        "POST",
        "/dashboard",
        {
            "name": "Conecta BI • Recursos do servidor",
            "collection_id": colecao,
            "description": "Cópia local. Últimas 24 horas até a última amostra. Acesso restrito à administração.",
        },
    )
    caminho = "/dashboard/" + str(painel["id"])
    resposta = api("PUT", caminho, {"dashcards": cartoes})
    if len(resposta.get("dashcards", [])) != len(cartoes):
        raise SystemExit("Confira a quantidade de cartões no Metabase.")
    return caminho


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    comandos = parser.add_subparsers(dest="acao", required=True)
    comandos.add_parser("atualizar")
    p = comandos.add_parser("publicar")
    p.add_argument("--banco", required=True, type=int)
    p.add_argument("--colecao", required=True, type=int)
    args = parser.parse_args()
    if args.acao == "atualizar":
        return atualizar()
    chave = getpass.getpass("Chave de API do Metabase local (oculta) ")

    def api(metodo, caminho, corpo=None):
        with closing(http.client.HTTPConnection("127.0.0.1", 3000, timeout=30)) as conn:
            conn.request(
                metodo,
                "/api" + caminho,
                json.dumps(corpo) if corpo else None,
                {"X-API-Key": chave, "Content-Type": "application/json"},
            )
            resposta = conn.getresponse()
            if not 200 <= resposta.status < 300:
                raise SystemExit(
                    f"Metabase HTTP {resposta.status} em {caminho}. Confira a coleção antes de repetir."
                )
            return json.load(resposta)

    print("http://127.0.0.1:3000" + publicar(api, args.banco, args.colecao))


if __name__ == "__main__":
    main()
