#!/usr/bin/env bash
# One private noVNC desktop per user. Never attach to an unrelated server.
set -euo pipefail
cd "$(dirname "$0")"
if [[ -z ${CODESPACES:-} ]]; then
    exec python3 main.py
fi

umask 077
state="${XDG_RUNTIME_DIR:-$HOME/.cache}/diamond-dynasty"
mkdir -p "$state"
exec 9>"$state/lock"
if ! flock -n 9; then
    echo "Game already running."
    if [[ -s "$state/info" ]]; then
        cat "$state/info"
    else
        echo "Desktop still starting. Run bash play.sh again in a moment."
    fi
    exit 0
fi
rm -f "$state/info"
web=6080
# Fail before installing anything or generating a misleading new password.
python3 - <<'PY'
import socket
with socket.socket() as sock:
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        sock.bind(("127.0.0.1", 6080))
        sock.listen()
    except OSError:
        raise SystemExit("Port 6080 is busy. Stop the older desktop in its terminal "
                         "or restart this Codespace, then run bash play.sh again.")
PY

novnc=${NOVNC_DIR:-/usr/share/novnc}
if ! command -v Xvfb >/dev/null || ! command -v x11vnc >/dev/null || ! command -v websockify >/dev/null || [[ ! -f "$novnc/vnc.html" ]]; then
    sudo apt-get update
    sudo apt-get install -y xvfb x11vnc novnc websockify python3-venv
fi
if [[ ! -x .venv/bin/python ]]; then
    python3 -m venv .venv || { sudo apt-get install -y python3-venv; python3 -m venv .venv; }
fi
.venv/bin/python -m pip install -q -r requirements.txt
export SDL_AUDIODRIVER=dummy
runtime=$(mktemp -d)
pids=()
cleanup() {
    rm -f "$state/info"
    for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null || true; done
    wait || true
    rm -f "$runtime"/{password,display,desktop.log}
    rmdir "$runtime" || true
}
trap cleanup EXIT
trap 'exit 130' INT TERM HUP
# Keep the display alive while the foreground game handles Ctrl+C and saves.
setsid Xvfb -displayfd 3 -screen 0 1280x800x24 -nolisten tcp 9>&- 3>"$runtime/display" >"$runtime/desktop.log" 2>&1 &
pids+=("$!")
for _ in {1..100}; do [[ -s "$runtime/display" ]] && break; sleep .1; done
[[ -s "$runtime/display" ]] || { tail -n 25 "$runtime/desktop.log" >&2; exit 1; }
export DISPLAY=":$(cat "$runtime/display")"
rfb=$(python3 - <<'PY'
import socket
with socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    print(sock.getsockname()[1])
PY
)
python3 -c 'import secrets;print(secrets.token_hex(4))' > "$runtime/password"
setsid x11vnc -display "$DISPLAY" -localhost -no6 -forever -shared -rfbport "$rfb" -passwdfile "$runtime/password" 9>&- >>"$runtime/desktop.log" 2>&1 &
pids+=("$!")
setsid websockify --web="$novnc" "127.0.0.1:$web" "127.0.0.1:$rfb" 9>&- >>"$runtime/desktop.log" 2>&1 &
pids+=("$!")
for port in "$rfb" "$web"; do
    for _ in {1..100}; do
        if (echo > "/dev/tcp/127.0.0.1/$port") 2>/dev/null; then break; fi
        sleep .1
    done
    (echo > "/dev/tcp/127.0.0.1/$port") 2>/dev/null || { tail -n 25 "$runtime/desktop.log" >&2; exit 1; }
done
for pid in "${pids[@]}"; do
    kill -0 "$pid" 2>/dev/null || { tail -n 25 "$runtime/desktop.log" >&2; exit 1; }
done
{
    echo "Keep port $web PRIVATE. Open vnc.html and select Connect."
    echo "Session password: $(cat "$runtime/password")"
    if [[ -n ${CODESPACE_NAME:-} && -n ${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-} ]]; then
        echo "https://$CODESPACE_NAME-$web.$GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN/vnc.html?autoconnect=1&resize=scale"
    fi
    echo "Local forwarding address http://localhost:$web/vnc.html"
} > "$state/info"
cat "$state/info"
.venv/bin/python main.py 9>&-
