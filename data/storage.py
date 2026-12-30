"""Local-only player progress, independent of working directory."""

import json
import os
import tempfile
from pathlib import Path

SAVE = Path(os.environ.get("DDL_SAVE_DIR", Path(__file__).resolve().parents[1] / "saves"))


def read(path, default, validate=None, notify=None):
    for candidate in (path, path.with_suffix(".bak")):
        try:
            data = json.loads(candidate.read_text(encoding="utf-8"))
            if type(data) is not type(default) or (validate and not validate(data)):
                continue
            if candidate != path and notify:
                notify(f"Recovered {path.stem} from backup")
            return data
        except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError):
            continue
    return default


def atomic(path, payload):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        name = Path(out.name)
        try:
            out.write(payload)
            out.flush()
            os.fsync(out.fileno())
        except OSError:
            out.close()
            name.unlink(missing_ok=True)
            raise
    try:
        os.replace(name, path)
    finally:
        name.unlink(missing_ok=True)


def save(path, data, validate=None):
    path.parent.mkdir(exist_ok=True, parents=True)
    payload = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False).encode()
    if path.exists():
        previous = path.read_bytes()
        try:
            old = json.loads(previous)
            valid = type(old) is type(data) and (not validate or validate(old))
        except (ValueError, TypeError, KeyError, IndexError, OverflowError):
            valid = False
        if valid:
            atomic(path.with_suffix(".bak"), previous)
        else:
            with tempfile.NamedTemporaryFile(
                dir=path.parent, prefix=path.stem + "-", suffix=".corrupt", delete=False
            ) as bad:
                bad.write(previous)
    atomic(path, payload)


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


def valid_profile(d):
    return (
        all(type(d.get(k, v)) is type(v) for k, v in DEFAULTS.items())
        and d.get("difficulty", 1) in range(4)
        and d.get("innings", 3) in (1, 3, 5, 7, 9)
        and len(d.get("record", [0, 0])) == 2
        and all(type(v) is int and v >= 0 for v in d.get("record", []))
        and all(type(i) is int and 0 <= i < 270 for i in d.get("cards", []))
    )


def profile(notify=None):
    path = SAVE / "profile.json"
    data = read(path, {}, valid_profile, notify) or read(path, {})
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
