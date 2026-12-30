#!/usr/bin/env bash
# Run from the Codespaces terminal. Only stop processes created by this run.
set -euo pipefail
cd "$(dirname "$0")"
if [[ -z ${CODESPACES:-} ]]; then
    exec python3 main.py
fi
exec 9>"/tmp/ddl-$UID.lock"
flock -n 9 || { echo 'Game is already running. Open the private forwarded game port.'; exit 0; }
if ! command -v Xvfb >/dev/null || ! command -v x11vnc >/dev/null || ! command -v websockify >/dev/null || [[ ! -f /usr/share/novnc/vnc.html ]]; then
    sudo apt-get update
    sudo apt-get install -y xvfb x11vnc novnc websockify
fi
python3 -m pip install -q -r requirements.txt
export SDL_AUDIODRIVER=dummy
runtime=$(mktemp -d)
pids=()
cleanup() {
    for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null || true; done
    rm -f "$runtime"/{password,display,desktop.log}
    rmdir "$runtime" || true
}
trap cleanup EXIT
trap 'exit 130' INT TERM
# Ask Xvfb for an unused display even if the old manual setup is running.
Xvfb -displayfd 3 -screen 0 1280x800x24 -nolisten tcp 3>"$runtime/display" >"$runtime/desktop.log" 2>&1 &
pids+=("$!")
for _ in {1..100}; do [[ -s "$runtime/display" ]] && break; sleep .1; done
[[ -s "$runtime/display" ]] || { cat "$runtime/desktop.log"; exit 1; }
export DISPLAY=":$(cat "$runtime/display")"
read -r web rfb < <(python3 - <<'PY'
import socket
def free(start):
    for port in range(start,start+20):
        with socket.socket() as s:
            try: s.bind(('127.0.0.1',port))
            except OSError: continue
            return port
    raise RuntimeError('No available port')
print(free(6080), free(5900))
PY
)
python3 -c 'import secrets;print(secrets.token_hex(4))' > "$runtime/password"
x11vnc -display "$DISPLAY" -localhost -no6 -forever -shared -rfbport "$rfb" -passwdfile "$runtime/password" >>"$runtime/desktop.log" 2>&1 &
pids+=("$!")
websockify --web=/usr/share/novnc "127.0.0.1:$web" "127.0.0.1:$rfb" >>"$runtime/desktop.log" 2>&1 &
pids+=("$!")
for port in "$rfb" "$web"; do
    for _ in {1..100}; do
        if (echo > "/dev/tcp/127.0.0.1/$port") 2>/dev/null; then break; fi
        sleep .1
    done
    (echo > "/dev/tcp/127.0.0.1/$port") 2>/dev/null || { cat "$runtime/desktop.log"; exit 1; }
done
echo "Keep port $web PRIVATE. Open in browser and choose vnc.html then Connect."
echo "Session password: $(cat "$runtime/password")"
if [[ -n ${CODESPACE_NAME:-} && -n ${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-} ]]; then
    echo "https://$CODESPACE_NAME-$web.$GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN/vnc.html?autoconnect=1&resize=scale"
fi
echo "Local forwarding address http://localhost:$web/vnc.html"
python3 main.py
