"""Local-only player progress, independent of working directory."""

import json
import os
import shutil
import tempfile
from pathlib import Path

SAVE = Path(os.environ.get("DDL_SAVE_DIR", Path(__file__).resolve().parents[1] / "saves"))


def read(path, default):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, type(default)):
            return data
    except (OSError, ValueError):
        pass
    return default


def save(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as out:
        json.dump(data, out, ensure_ascii=False, indent=2)
        name = out.name
    try:
        if path.is_file():
            shutil.copyfile(path, path.with_suffix(".bak"))
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


DEFAULTS = dict(
    sound=True,
    fullscreen=False,
    guide=True,
    difficulty=1,
    innings=3,
    credits=3,
    cards=[],
    best=0,
    highscore=0,
    fielding=True,
    record=[0, 0],
)


def profile():
    data = read(SAVE / "profile.json", {})
    result = {
        k: data[k] if type(data.get(k)) is type(v) else v.copy() if isinstance(v, list) else v
        for k, v in DEFAULTS.items()
    }
    if result["difficulty"] not in range(4):
        result["difficulty"] = 1
    if result["innings"] not in (1, 3, 5, 7, 9):
        result["innings"] = 3
    if len(result["record"]) != 2 or any(type(i) is not int or i < 0 for i in result["record"]):
        result["record"] = [0, 0]
    result["cards"] = list(
        dict.fromkeys(i for i in result["cards"] if type(i) is int and 0 <= i < 270)
    )
    return result
