#!/bin/bash
# Uso no Ubuntu do projeto, com sudo. Não altera o Compose nem reinicia contêineres.
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [[ $EUID != 0 || ! -r /sys/fs/cgroup/cgroup.controllers || ! -x /usr/bin/docker ]]; then
    echo 'É necessário sudo, Docker e cgroup v2 no host Ubuntu.' >&2
    exit 1
fi
for ferramenta in curl runuser systemctl; do command -v "$ferramenta" >/dev/null; done
for conta in jaime renan felipe; do id -u "$conta" >/dev/null; done
/usr/bin/python3 -I -c 'import sqlite3, socketserver'
destino=/usr/local/lib/conecta-monitor
install -d -m 0755 "$destino"
install -m 0644 coletor.py painel.py index.html "$destino/"
install -m 0755 medir.py /usr/local/bin/conecta-medir
install -m 0644 conecta-inventario.{timer,service} conecta-monitor.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable conecta-inventario.timer conecta-monitor.service
systemctl restart conecta-inventario.service
systemctl restart conecta-inventario.timer conecta-monitor.service
for tentativa in {1..15}; do
    if runuser -u jaime -- curl -fs --max-time 3 --unix-socket /run/conecta-monitor/painel.sock http://localhost/api/15 |
        /usr/bin/python3 -I -c 'import json, sys
dados = json.load(sys.stdin)
assert dados["admin"] and dados["atual"]["total"] > 0
print("PAINEL_OK")
for r in dados["recursos"]:
    print(r["nome"], r["estado"])' 2>/dev/null; then
        exit 0
    fi
    sleep 1
done
echo 'Verifique systemctl status conecta-monitor.service conecta-inventario.service' >&2
exit 1
