"""Read-only MCP server for Band Desktop. No shell, network, keys or arbitrary paths."""
import json
import sys
from pipeline.lab import state

METHODS = {"sentinel_last_gate": ("latest", "Inspect the latest Pipeline Sentinel decision."),
           "sentinel_demo": ("demo", "Compare smoke, lab, recalled burst and repaired checkout.")}
FIELDS = ("id", "at", "commit", "mode", "backend", "pool", "before", "checks", "evidence",
          "incident", "forecast", "decision", "promoted", "saved", "sha256", "plan")


def receipt(item):
    return {k: item[k] for k in FIELDS if k in item}


def inspect(name):
    path = state() / (METHODS[name][0] + ".json")
    if path.is_symlink() or path.stat().st_size > 100_000:
        raise ValueError
    obj = json.loads(path.read_text(encoding="utf-8"))
    if name == "sentinel_demo":
        return {"complete": obj["complete"], "steps": [receipt(x) for x in obj["steps"]]}
    return receipt(obj)


def handle(msg):
    if not isinstance(msg, dict) or "id" not in msg:
        return
    response = {"jsonrpc": "2.0", "id": msg["id"]}
    method = msg.get("method")
    params = msg.get("params") or {}
    if not isinstance(params, dict):
        return {**response, "error": {"code": -32602, "message": "Invalid params"}}
    if method == "initialize":
        version = params.get("protocolVersion")
        if version not in ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25"):
            version = "2025-11-25"
        result = {"protocolVersion": version, "capabilities": {"tools": {}},
                  "serverInfo": {"name": "pipeline-sentinel", "version": "1.0.0"}}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": [{"name": name, "description": data[1],
                 "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
                 "annotations": {"readOnlyHint": True, "openWorldHint": False}}
                 for name, data in METHODS.items()]}
    elif method == "tools/call":
        name = params.get("name")
        if not isinstance(name, str) or name not in METHODS or params.get("arguments", {}) != {}:
            return {**response, "error": {"code": -32602, "message": "Unknown tool or arguments"}}
        try:
            text, failed = json.dumps(inspect(name)), False
        except (OSError, TypeError, ValueError, KeyError, RecursionError):
            text, failed = "No readable receipt. Run the demo in the project folder first.", True
        result = {"content": [{"type": "text", "text": text}], "isError": failed}
    else:
        return {**response, "error": {"code": -32601, "message": "Method not found"}}
    return {**response, "result": result}


if __name__ == "__main__":
    for line in sys.stdin:
        try:
            response = handle(json.loads(line))
        except (ValueError, RecursionError):
            response = {"jsonrpc": "2.0", "id": None,
                        "error": {"code": -32700, "message": "Invalid JSON"}}
        if response:
            print(json.dumps(response), flush=True)
