#!/bin/bash
# Cloud saves of Lights Out: Patient Zero, a small service of its own. Safe to run again: it updates itself, and the saves and the key stay.
# It changes nothing of the other games, of Agora or of Warhammer Survivors, and opens no port.
set -eu
[ "$(id -u)" = 0 ] || { echo "Βάλε sudo μπροστά: sudo bash install.sh"; exit 1; }
SRC=${SRC:-https://raw.githubusercontent.com/polemarxos/Light-Out-Patient-Zero/main/server/lights_cloud.js}
if ! (exec 3<>/dev/tcp/127.0.0.1/1884) 2>/dev/null; then echo "ΠΡΟΒΛΗΜΑ: ο server των παιχνιδιών (mosquitto-bg) δεν τρέχει σε αυτό το μηχάνημα"; exit 1; fi
N=; for n in /opt/peerjs-bg/node/bin/node "$(command -v node || true)"; do [ -n "$n" ] && [ -x "$n" ] && "$n" -e 'process.exit(+process.versions.node.split(".")[0]>=16?0:1)' && { N=$n; break; }; done
if [ -z "$N" ]; then apt-get update -qq && apt-get install -y -qq nodejs >/dev/null; N=$(command -v node); fi
id lightscloud >/dev/null 2>&1 || useradd -r -s /usr/sbin/nologin -d /var/lib/lights-cloud lightscloud
mkdir -p /opt/lights-cloud /var/lib/lights-cloud
curl -fsSL "$SRC" -o /opt/lights-cloud/new.js; "$N" --check /opt/lights-cloud/new.js; mv /opt/lights-cloud/new.js /opt/lights-cloud/lights_cloud.js
chown -R lightscloud:lightscloud /var/lib/lights-cloud; chmod 700 /var/lib/lights-cloud
# Node is started through a small file, so backup tools that follow the service do not take the whole of Node along
printf '#!/bin/sh\nexec "%s" /opt/lights-cloud/lights_cloud.js run\n' "$N" > /opt/lights-cloud/run; chmod 755 /opt/lights-cloud/run
cat > /usr/local/bin/lights-cloud <<W
#!/bin/sh
# lights-cloud (what is kept) · lights-cloud key · lights-cloud newkey · lights-cloud dropold
[ "\$(id -u)" = 0 ] || exec sudo "\$0" "\$@"
runuser -u lightscloud -- "$N" /opt/lights-cloud/lights_cloud.js "\${1:-status}"
case "\${1:-}" in newkey|dropold) systemctl restart lights-cloud;; esac
W
chmod 755 /usr/local/bin/lights-cloud
cat > /etc/systemd/system/lights-cloud.service <<U
[Unit]
Description=Cloud saves of Lights Out: Patient Zero
After=network.target mosquitto-bg.service
StartLimitIntervalSec=0
[Service]
User=lightscloud
ExecStart=/opt/lights-cloud/run
Restart=always
RestartSec=5
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
PrivateTmp=true
ReadWritePaths=/var/lib/lights-cloud
[Install]
WantedBy=multi-user.target
U
systemctl daemon-reload; systemctl enable lights-cloud >/dev/null 2>&1; SINCE=$(date '+%F %T'); systemctl restart lights-cloud || true
OK=; for _ in 1 2 3 4 5 6 7 8 9 10; do sleep 1; if systemctl is-active --quiet lights-cloud && journalctl -u lights-cloud --since "$SINCE" --no-pager | grep -q connected; then OK=1; break; fi; done
if [ -n "$OK" ]; then
  echo "OK: το cloud του Lights Out τρέχει"; echo; lights-cloud; echo
  echo "Αντέγραψε την παρακάτω γραμμή στο GitHub: Light-Out-Patient-Zero > Settings > Secrets and variables > Actions > New repository secret, με όνομα CLOUD_KEY"
  echo; lights-cloud key; echo; echo "Μην τη στείλεις σε κανέναν και μην τη βάλεις σε αρχείο του repo."
else echo "ΠΡΟΒΛΗΜΑ: στείλε μου ό,τι γράφει εδώ κάτω"; journalctl -u lights-cloud -n 15 --no-pager; exit 1; fi
