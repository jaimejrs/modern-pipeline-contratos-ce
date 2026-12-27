"""Amostras do Linux e cgroups v2. Unidades persistidas em MiB, segundos e % do host."""

import os
import re
import shutil
import sqlite3
import time
from pathlib import Path

CG = Path("/sys/fs/cgroup")
DOCKER = Path("/run/conecta-inventario")
SERVICOS = ("airflow-scheduler", "airflow-api-server", "airflow-dag-processor", "minio", "postgres")
MIB = 1024**2
INTERVALO = 10
RETENCAO = 7 * 86400


def banco(caminho):
    db = sqlite3.connect(caminho, timeout=5)
    db.row_factory = sqlite3.Row
    db.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS servidor (
            t INTEGER PRIMARY KEY, total REAL, disponivel REAL, swap_total REAL,
            swap REAL, disco_total REAL, disco_livre REAL, cpu REAL, pressao REAL, oom INTEGER
        );
        CREATE TABLE IF NOT EXISTS recursos (
            t INTEGER, tipo TEXT, nome TEXT, estado TEXT, ram REAL, limite REAL,
            swap REAL, cpu REAL, oom INTEGER, PRIMARY KEY(t,tipo,nome)
        ) WITHOUT ROWID;
        CREATE TABLE IF NOT EXISTS execucoes (
            t INTEGER, usuario TEXT, programa TEXT, ambiente TEXT, carga TEXT, dbt INTEGER,
            duckdb INTEGER, limite_mib INTEGER, duracao REAL, rss REAL, cpu_s REAL, saida INTEGER
        );
        CREATE INDEX IF NOT EXISTS por_fim ON execucoes (t);
    """)
    return db


def campos(path):
    return {k.rstrip(":"): int(v) for k, v, *_ in map(str.split, path.read_text().splitlines())}


def diferenca(novo, antigo):
    if antigo is not None and novo is not None and novo >= antigo:
        return novo - antigo


def tamanho(path):
    try:
        valor = path.read_text().strip()
        if valor != "max":
            return round(int(valor) / MIB, 2)
    except (OSError, ValueError):
        return None


def maquina(anterior, proc=Path("/proc")):
    mem = campos(proc / "meminfo")
    disco = shutil.disk_usage("/")
    cpu = [int(x) for x in (proc / "stat").read_text().splitlines()[0].split()[1:9]]
    soma, ocioso = sum(cpu), cpu[3] + cpu[4]
    mortes = campos(proc / "vmstat").get("oom_kill")
    antes, descanso, oom = anterior or (None, None, None)
    dt = diferenca(soma, antes)
    uso = round(100 * (1 - (ocioso - descanso) / dt), 2) if dt and 0 <= ocioso - descanso <= dt else None
    try:
        psi = float(re.search(r"some avg10=([0-9.]+)", (proc / "pressure/memory").read_text())[1])
    except (OSError, TypeError, ValueError):
        psi = None
    linha = (
        mem["MemTotal"] / 1024,
        mem["MemAvailable"] / 1024,
        mem["SwapTotal"] / 1024,
        (mem["SwapTotal"] - mem["SwapFree"]) / 1024,
        disco.total / MIB,
        disco.free / MIB,
        uso,
        psi,
        diferenca(mortes, oom),
    )
    return linha, (soma, ocioso, mortes)


def inventario(arquivo=DOCKER):
    """Apenas IDs locais e estados enumerados. Informação velha vira indisponível."""
    try:
        if time.time() - arquivo.stat().st_mtime > 100:
            return {}
        linhas = arquivo.read_text().splitlines()
    except OSError:
        return {}
    servicos = {}
    for linha in linhas:
        partes = linha.split(maxsplit=3)
        if len(partes) != 4:
            continue
        ident, nome, estado, status = partes
        if nome not in SERVICOS or not re.fullmatch("[0-9a-f]{64}", ident):
            continue
        if estado == "running":
            estado = "ativo"
            for sinal, rotulo in (
                ("(healthy)", "saudável"),
                ("(unhealthy)", "falha"),
                ("(health: starting)", "iniciando"),
            ):
                if sinal in status:
                    estado = rotulo
        else:
            estado = "parado"
        # docker ps lista primeiro a instância mais recente.
        servicos.setdefault(nome, (ident, estado))
    return servicos


def grupos(contas, servicos, raiz=CG):
    for uid, nome in contas.items():
        pasta = raiz / "user.slice" / f"user-{uid}.slice"
        yield "usuario", nome, pasta, "ativo" if pasta.is_dir() else "sem sessão"
    for nome in SERVICOS:
        ident, estado = servicos.get(nome, (None, "sem inventário"))
        pasta = None
        if ident and estado != "parado":
            pasta = raiz / "system.slice" / f"docker-{ident}.scope"
            if not pasta.exists():
                pasta = raiz / "docker" / ident
        yield "servico", nome, pasta, estado


def recurso(pasta, estado, anterior, agora):
    vazio = (None,) * 5
    if not pasta or estado == "sem sessão":
        return (estado, *vazio), None
    try:
        chave = (pasta, pasta.stat().st_ino)
        cpu = campos(pasta / "cpu.stat")["usage_usec"]
        mortes = campos(pasta / "memory.events")["oom_kill"]
        ram = tamanho(pasta / "memory.current")
        if ram is None:
            return ("sem medição", *vazio), None
    except (OSError, KeyError, ValueError):
        return ("sem medição", *vazio), None
    uso = oom = None
    if anterior and anterior[0] == chave:
        _, antes, ciclos, antigos = anterior
        delta = diferenca(cpu, ciclos)
        if agora > antes and delta is not None:
            uso = round(delta / ((agora - antes) * 1e4 * (os.cpu_count() or 1)), 2)
        oom = diferenca(mortes, antigos)
    linha = (
        estado,
        ram,
        tamanho(pasta / "memory.max"),
        tamanho(pasta / "memory.swap.current"),
        uso,
        oom,
    )
    return linha, (chave, agora, cpu, mortes)


def amostrar(db, contas, anterior):
    t, agora = int(time.time()), time.monotonic()
    linha, anterior["host"] = maquina(anterior.get("host"))
    with db:
        db.execute("INSERT OR REPLACE INTO servidor VALUES (?,?,?,?,?,?,?,?,?,?)", (t, *linha))
        for tipo, nome, pasta, estado in grupos(contas, inventario()):
            k = (tipo, nome)
            valores, anterior[k] = recurso(pasta, estado, anterior.get(k), agora)
            db.execute(
                "INSERT OR REPLACE INTO recursos VALUES (?,?,?,?,?,?,?,?,?)", (t, tipo, nome, *valores)
            )
        if t >= anterior.get("limpar", 0):
            for tabela in ("servidor", "recursos", "execucoes"):
                db.execute(f"DELETE FROM {tabela} WHERE t < ?", (t - RETENCAO,))
            anterior["limpar"] = t + 3600


def painel(db, minutos, usuario, admin):
    """Filtra na consulta. O navegador de um participante nunca recebe dados dos colegas."""
    agora = int(time.time())
    inicio = agora - minutos * 60
    passo = max(INTERVALO, minutos * 60 // 240)
    args = {"inicio": inicio, "passo": passo, "todos": admin, "eu": usuario}

    def consulta(sql):
        return [dict(linha) for linha in db.execute(sql, args)]

    atual = consulta("SELECT * FROM servidor ORDER BY t DESC LIMIT 1")
    if not atual:
        return {}
    args["t"] = atual[0]["t"]
    serie = consulta("""
        SELECT MAX(t) t, MAX(total - disponivel) ram, MIN(disponivel) disponivel,
               MAX(swap) swap, MAX(cpu) cpu, MAX(pressao) pressao, SUM(oom) oom
        FROM servidor WHERE t >= :inicio GROUP BY t / :passo ORDER BY t
    """)
    recursos = consulta("""
        SELECT * FROM recursos WHERE t = :t AND (:todos OR tipo='servico' OR nome=:eu)
        ORDER BY tipo, nome
    """)
    curvas = consulta("""
        SELECT MAX(t) t, tipo, nome, MAX(ram) ram, MAX(cpu) cpu, MAX(swap) swap, SUM(oom) oom
        FROM recursos WHERE t >= :inicio AND (:todos OR tipo='servico' OR nome=:eu)
        GROUP BY t / :passo, tipo, nome ORDER BY t
    """)
    execucoes = consulta("""
        SELECT * FROM execucoes WHERE t >= :inicio AND (:todos OR usuario=:eu)
        ORDER BY t DESC, rowid DESC LIMIT 501
    """)
    return {
        "agora": agora,
        "atual": atual[0],
        "serie": serie,
        "recursos": recursos,
        "curvas": curvas,
        "execucoes": execucoes[:500],
        "truncado": len(execucoes) > 500,
        "usuario": usuario,
        "admin": admin,
        "passo": passo,
    }
