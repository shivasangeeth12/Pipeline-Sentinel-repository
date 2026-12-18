"""Public, isolated checkout rehearsal. Run with a single Uvicorn worker."""
import asyncio
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from time import monotonic

ROOT = Path(__file__).resolve().parent
ASSETS = {
    "/": ("demo/index.html", "text/html; charset=utf-8"),
    "/lab.css": ("demo/lab.css", "text/css; charset=utf-8"),
    "/lab.js": ("demo/lab.js", "text/javascript; charset=utf-8"),
    "/replay.mp4": ("docs/Pipeline-Sentinel-Demo.mp4", "video/mp4"),
}
GATE = asyncio.Lock()
LAST_STARTED = -10.0
POLICY = ("default-src 'self'; base-uri 'none'; object-src 'none'; "
          "frame-ancestors 'none'; form-action 'none'; style-src 'self' 'unsafe-inline'; "
          "connect-src 'self'; img-src 'self' data:")


def execute(shoppers):
    """Only bounded numeric input reaches the fixed CLI. No uploaded files or secrets."""
    if type(shoppers) is not int or not 4 <= shoppers <= 10:
        raise ValueError
    with tempfile.TemporaryDirectory(prefix="lab-") as tmp:
        env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "TEMP", "TMP", "WINDIR")
               if k in os.environ}
        env.update(SENTINEL_HOME=tmp, NO_COLOR="1", PYTHONDONTWRITEBYTECODE="1")
        subprocess.run([sys.executable, str(ROOT/"sentinel.py"), "demo", "--offline",
                        "--shoppers", str(shoppers)], env=env, cwd=ROOT, timeout=35,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        data = json.loads((Path(tmp)/"demo.json").read_bytes())
        if data["complete"] is not True or len(data["steps"]) != 4:
            raise ValueError
        fields = ("id", "pool", "checks", "incident", "forecast", "decision",
                  "sha256", "plan", "promoted", "elapsed_ms", "saved")
        steps = [{k: step[k] for k in fields if k in step} for step in data["steps"]]
        return {"backend": "Isolated SQLite rehearsal", "shoppers": shoppers, "steps": steps}


def output(status, value):
    return status, "application/json", json.dumps(value).encode(), []


def asset(path, headers):
    location, mime = ASSETS[path]
    buf = (ROOT / location).read_bytes()
    if mime != "video/mp4":
        return 200, mime, buf, []
    extra = [(b"accept-ranges", b"bytes")]
    size = len(buf)
    if b"range" in headers:
        match = re.fullmatch(rb"bytes=(\d{1,10})-(\d{0,10})", headers[b"range"])
        if match:
            first = int(match[1])
            last = min(int(match[2] or size-1), size-1)
            if first <= last:
                extra.append((b"content-range", f"bytes {first}-{last}/{size}".encode()))
                return 206, mime, buf[first:last+1], extra
        return 416, mime, b"", [(b"content-range", f"bytes */{size}".encode())]
    return 200, mime, buf, extra


async def respond(scope):
    global LAST_STARTED
    path, method = scope["path"], scope["method"]
    headers = dict(scope["headers"])
    if method in ("HEAD", "GET"):
        if path == "/healthz":
            return output(200, {"service": "pipeline-sentinel", "status": "ready"})
        if path in ASSETS:
            return asset(path, headers)
        return output(404, {"error": "Unknown route."})
    if method != "POST" or path != "/api/run":
        return output(405, {"error": "Method not allowed."})
    if headers.get(b"x-sentinel-lab") != b"1" or headers.get(b"content-length", b"0") != b"0" or b"transfer-encoding" in headers:
        return output(400, {"error": "Use the release simulator."})
    match = re.fullmatch(rb"shoppers=([4-9]|10)", scope["query_string"])
    if not match:
        return output(400, {"error": "Choose 4 to 10 shoppers."})
    if GATE.locked() or monotonic() - LAST_STARTED < 2:
        return output(429, {"error": "A test is running. Try again in a few seconds."})
    async with GATE:
        LAST_STARTED = monotonic()
        try:
            result = await asyncio.to_thread(execute, int(match[1]))
            return output(200, result)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError):
            return output(503, {"error": "The test could not finish. Please retry."})


async def app(scope, receive, send):
    if scope["type"] != "http":
        return
    status, mime, body, extra = await respond(scope)
    headers = [(b"content-type", mime.encode()), (b"content-length",str(len(body)).encode()),
               (b"content-security-policy", POLICY.encode()), (b"x-content-type-options", b"nosniff"),
               (b"referrer-policy", b"no-referrer"), (b"x-robots-tag", b"noindex"),
               (b"cache-control", b"public, max-age=3600" if mime == "video/mp4" else b"no-store")]
    await send({"type":"http.response.start", "status":status, "headers":headers+extra})
    await send({"type":"http.response.body", "body": b"" if scope["method"] == "HEAD" else body})
