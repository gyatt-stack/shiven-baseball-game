import os
import shutil
import socket
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("bash") and shutil.which("flock"), "Linux desktop launcher")
class Launcher(unittest.TestCase):
    def test_launcher_refuses_when_6080_is_taken(self):
        with tempfile.TemporaryDirectory() as tmp, socket.socket() as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind(("127.0.0.1", 6080))
            except OSError:
                self.skipTest("port 6080 already occupied")
            s.listen()
            r = subprocess.run(
                ["bash", "play.sh"],
                cwd=ROOT,
                env=os.environ | {"CODESPACES": "true", "XDG_RUNTIME_DIR": tmp},
                capture_output=True,
                text=True,
                timeout=10,
            )
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("6080", r.stderr)
            self.assertNotIn("password", r.stdout.lower())

    def test_second_launch_reuses_session(self):
        import fcntl

        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "diamond-dynasty"
            state.mkdir()
            info = "Session password: 0011ffab"
            (state / "info").write_text(info)
            with (state / "lock").open("w") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                r = subprocess.run(
                    ["bash", "play.sh"],
                    cwd=ROOT,
                    env=os.environ | {"CODESPACES": "true", "XDG_RUNTIME_DIR": tmp},
                    capture_output=True,
                    text=True,
                    timeout=10,
                    check=True,
                )
                self.assertIn(info, r.stdout)
