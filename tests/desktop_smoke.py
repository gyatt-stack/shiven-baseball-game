"""Optional Linux integration test. Requires free port 6080 and desktop tools.
Run with python -m tests.desktop_smoke from a checkout with its .venv installed.
"""

import json
import os
import signal
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen

LAUNCH = """
from game import Game
from data.teams import getteam
import pygame as p

g=Game()
s=g.screens['league']
s.open("SEASON")
s.new(getteam('SEA'))
s.edit=s.confirm=False
s.handleevent(p.event.Event(p.KEYDOWN, key=p.K_RETURN))
a=g.screens['quickplay'].gameplay
a.m.runs[0]=10
a.throw()
g.run()
"""


def check():
    root = Path.cwd()
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for f in ("play.sh", "requirements.txt", ".venv"):
            (folder / f).symlink_to(root / f)
        (folder / "main.py").write_text(LAUNCH)
        env = os.environ | dict(
            CODESPACES="true",
            XDG_RUNTIME_DIR=tmp,
            DDL_SAVE_DIR=tmp,
            PYTHONPATH=str(root) + os.pathsep + os.environ.get("PYTHONPATH", ""),
        )
        env.pop("SDL_VIDEODRIVER", None)
        season = folder / "season.json"
        proc = subprocess.Popen(
            ["bash", "play.sh"],
            cwd=tmp,
            env=env,
            start_new_session=True,
            stdout=subprocess.PIPE,
            text=True,
        )
        try:
            for _ in range(600):
                if proc.poll() is not None:
                    raise RuntimeError("launcher failed")
                if season.exists() and json.loads(season.read_text()).get("in_progress"):
                    break
                time.sleep(0.1)
            else:
                raise RuntimeError("no saved pitch")
            with urlopen("http://127.0.0.1:6080/vnc.html", timeout=5) as page:
                assert b"noVNC" in page.read()
            another = subprocess.check_output(
                ["bash", "play.sh"], cwd=tmp, env=env, text=True, timeout=5
            )
            os.killpg(proc.pid, signal.SIGINT)
            output = proc.communicate(timeout=10)[0]
            password = next(
                line for line in output.splitlines() if line.startswith("Session password:")
            )
            assert password in another and len(password.split()[-1]) == 8
            result = json.loads(season.read_text())
            assert not result.get("in_progress") and len(result["history"]) == 1
            assert not (folder / "diamond-dynasty/info").exists()
            print("Desktop served, second launch matched, Ctrl+C recorded", result["history"][0])
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGTERM)
                proc.wait(timeout=10)


if __name__ == "__main__":
    check()
