"""Read only the example's capacity field. Build, run and promote a zipapp locally."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import uuid
import zipapp

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "shop" / "__main__.py"
INFRA = ROOT / "shop" / "infra.json"


def state():
    return Path(os.getenv("SENTINEL_HOME") or ROOT / ".sentinel").resolve()


def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
    try:
        os.replace(f.name, path)
    finally:
        Path(f.name).unlink(missing_ok=True)


def write_json(path, obj):
    atomic(path, (json.dumps(obj, indent=2, ensure_ascii=True) + "\n").encode())


def capacity(raw):
    def unique(pairs):
        if len(pairs) != 1:
            raise ValueError("Expected one capacity field")
        return dict(pairs)
    data = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(data, dict) or type(data.get("pool")) is not int or not 1 <= data["pool"] <= 64:
        raise ValueError("Expected one integer pool between 1 and 64")
    return data["pool"]


def git(*args):
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, timeout=5,
                                       stderr=subprocess.DEVNULL).decode().strip()
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return ""


def context(path, base):
    revision = git("rev-parse", "--short=12", "HEAD")
    if not re.fullmatch(r"[0-9a-f]{7,12}", revision):
        revision = "unversioned"
    elif git("status", "--porcelain", "--", "shop"):
        revision += "-dirty"
    baseline, origin = 10, "reference"
    if path.resolve() == INFRA.resolve():
        if base is None:
            base = "HEAD" if revision.endswith("-dirty") else "HEAD^"
        if not re.fullmatch(r"HEAD\^?|[a-fA-F0-9]{7,64}", base):
            raise ValueError("Use HEAD, HEAD^ or a commit hash")
        raw = git("show", f"{base}:shop/infra.json")
        if raw:
            try:
                baseline, origin = capacity(raw), base[:12]
            except ValueError:
                origin = "reference (invalid parent)"
    return {"commit": revision, "before": baseline, "origin": origin,
            "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "id": "DEP-" + uuid.uuid4().hex[:10].upper()}


def build(target, pool):
    # Only the bundled service enters the artifact. Never package workspace secrets.
    src = SOURCE.read_bytes()
    compile(src, "checkout", "exec")
    app = target.parent / "src"
    app.mkdir()
    (app / "__main__.py").write_bytes(src)
    (app / "infra.json").write_text(json.dumps({"pool": pool}), encoding="utf-8")
    for file in app.iterdir():
        os.utime(file, (946728000, 946728000))
    zipapp.create_archive(app, target)
    return hashlib.sha256(target.read_bytes()).hexdigest()


def wave(artifact, n):
    # Isolated Python, fixed command, empty provider credentials.
    env = {k: os.environ[k] for k in ("SYSTEMROOT", "SystemRoot", "WINDIR", "TEMP", "TMP", "PATH")
           if k in os.environ}
    raw = subprocess.run([sys.executable, "-I", str(artifact), str(n)],
                         capture_output=True, timeout=15, check=True, env=env)
    result = json.loads(raw.stdout)
    if (not isinstance(result, dict) or set(result) != {"shoppers", "served", "missed"}
            or any(type(v) is not int or v < 0 for v in result.values())
            or result["shoppers"] != n or result["served"] + result["missed"] != n):
        raise ValueError("Invalid checkout result")
    return result
