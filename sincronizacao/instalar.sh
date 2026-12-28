#!/bin/bash
# Executar no host a partir de uma revisão conferida.
set -euo pipefail
cd -- "$(dirname -- "$0")"
raiz=/opt/projeto-contratos-prod
destino=/usr/local/lib/conecta-sync
if [[ $EUID != 0 || ! -d /run/systemd/system || ! -x /usr/bin/git ]]; then
    echo 'Use sudo no servidor Ubuntu com Git e systemd.' >&2
    exit 1
fi
for ferramenta in curl runuser useradd systemctl; do command -v "$ferramenta" >/dev/null; done
/usr/bin/python3 -I -c 'import sqlite3, fcntl'
if [[ -L "$raiz" || ( -e "$raiz" && ! -f "$destino/sincronizar.py" ) ]]; then
    echo "Destino preexistente preservado. Confira $raiz antes de instalar." >&2
    exit 1
fi
if ! id -u conecta-sync >/dev/null 2>&1; then
    useradd --system --user-group --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin conecta-sync
fi
if [[ $(id -Gn conecta-sync) != conecta-sync || $(id -u conecta-sync) == 0 ]]; then
    echo 'Conta de sincronização incompatível.' >&2
    exit 1
fi
if [[ -e "$raiz" ]]; then
    [[ -d "$raiz" && $(stat -c %U "$raiz") == conecta-sync ]] || exit 1
else
    install -d -o conecta-sync -g conecta-sync -m 0755 "$raiz"
fi
install -d -m 0755 "$destino"
install -m 0644 sincronizar.py "$destino/"
install -m 0644 conecta-sync.{service,timer} /etc/systemd/system/
systemctl daemon-reload
systemctl start conecta-sync.service || echo 'Confira o histórico da primeira consulta.' >&2
systemctl enable --now conecta-sync.timer
bash ../monitoramento/instalar.sh
systemctl is-active --quiet conecta-sync.timer
runuser -u jaime -- curl -fsS --unix-socket /run/conecta-monitor/painel.sock http://localhost/api/15 |
    /usr/bin/python3 -I -c 'import json,sys
s=json.load(sys.stdin).get("sincronizacao")
if not s or not s.get("ultimo"):
    sys.exit("Painel sem histórico. Consulte systemctl status conecta-sync.service")
e=s["ultimo"]
if e["estado"] not in ("em_dia","atualizado") or not e["servidor"] or e["servidor"]!=e["remoto"]:
    sys.exit("Confira Deploy e sincronização. Último estado " + e["estado"])
print("SINCRONIZACAO_OK",e["servidor"])'
