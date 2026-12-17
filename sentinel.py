"""Run 'python sentinel.py demo' from a clean checkout. No pip install needed."""
import argparse
from getpass import getpass
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from pipeline import engine, lab, ui

EXAMPLES = lab.ROOT / "examples"
ENTRY = Path(__file__).resolve()
KEYS = ("HINDSIGHT_API_KEY", "HINDSIGHT_URL", "GROQ_API_KEY", "BANK_ID", "GROQ_MODEL")


def setup():
    print("Credentials are saved in plaintext under .sentinel/keys.json. Use a private computer.")
    print("Use a dedicated Hindsight Cloud bank. Environment variables take priority.")
    path = lab.state() / "keys.json"
    if path.exists() and input("Replace the existing local settings? [y/N] ").lower() != "y":
        return 0
    key = getpass("Hindsight Cloud key (hidden): ").strip()
    if not key:
        raise ValueError("Missing key")
    settings = {"HINDSIGHT_API_KEY": key,
                "BANK_ID": input("Existing bank ID [sentinel-tickets]: ").strip() or "sentinel-tickets",
                "GROQ_API_KEY": getpass("Optional Groq key (hidden, Enter to skip): ").strip()}
    lab.write_json(path, settings)
    print("Local settings saved. Run demo --live, adding --ai if you provided a Groq key.")
    return 0


def settings():
    path = lab.state() / "keys.json"
    if path.is_file():
        values = json.loads(path.read_text(encoding="utf-8"))
        for k in KEYS:
            if k == "HINDSIGHT_API_KEY" and os.getenv("HINDSIGHT_URL", "").startswith("http://"):
                continue  # Never copy a saved cloud credential to a local server.
            if k in values and isinstance(values[k], str):
                os.environ.setdefault(k, values[k])


def history():
    runs = sorted((lab.state() / "runs").glob("*.json"), key=lambda p: p.stat().st_mtime_ns)
    if not runs:
        print("No runs yet. Start with demo.")
    for run in runs[-15:]:
        r = json.loads(run.read_text(encoding="utf-8"))
        print(r["at"], r["id"], r["backend"].ljust(17), str(r["pool"]).rjust(2),
              r["decision"].ljust(9), r.get("incident", "-"))
    return 0


def demo(args):
    lab.write_json(lab.state() / "demo.json", {"complete": False, "steps": []})
    print(ui.tint("\n  PIPELINE SENTINEL   /   Ticket checkout   /   Release rehearsal"))
    print("  " + ("Live Hindsight" if args.live else "Offline SQLite rehearsal") +
          (" + Groq" if args.ai else "") + "   |   Synthetic shoppers   |   Local staging only\n")
    steps = []
    flags = ["--live" if args.live else "--offline"]
    incident = None

    def run(title, cmd, path, extra, expected):
        print(ui.tint("  " + title, "97"), flush=True)
        if args.interactive:
            input("  Enter to run > ")
        params = [sys.executable, str(ENTRY), cmd, str(path), *extra]
        if cmd != "preview":
            params.extend(flags)
        if cmd == "gate":
            params.extend(["--require", incident])
            if args.ai:
                params.append("--ai")
        t0 = time.monotonic()
        child = subprocess.run(params)
        r = json.loads((lab.state() / "latest.json").read_text(encoding="utf-8"))
        steps.append({"title": title, "elapsed_ms": round(1000 * (time.monotonic() - t0)), **r})
        lab.write_json(lab.state() / "demo.json", {"complete": False, "steps": steps})
        if r["decision"] != expected or child.returncode != engine.CODES[expected]:
            raise RuntimeError("Demo stopped. Inspect the most recent decision above.")
        return r

    cold = run("01   WITHOUT MEMORY", "preview", EXAMPLES / "repeat.json", [], "PREVIEW")
    failure = run("02   REPRODUCE THE FIRST INCIDENT", "lab", EXAMPLES / "incident.json",
                  ["--shoppers", str(args.shoppers)], "RECORDED")
    incident = failure["id"]
    warm = run("03   NEW PROCESS, SAME CANDIDATE", "gate", EXAMPLES / "repeat.json", [], "BLOCK")
    fix = run("04   RESTORE CAPACITY", "gate", EXAMPLES / "fix.json", [], "ALLOW")
    if (cold["sha256"] != warm["sha256"] or incident not in warm["evidence"] or
            warm["plan"][-1] < args.shoppers or not warm["checks"][-1]["missed"] or
            not fix["promoted"] or not failure["checks"][-1]["missed"]):
        raise RuntimeError("Comparison incomplete. Inspect reports in .sentinel.")
    lab.write_json(lab.state() / "demo.json", {"complete": True, "steps": steps})
    print(ui.tint("  VERIFIED   Same candidate, new test. The staging file holds the fix.", "92"))
    print("  Open .sentinel/demo.json for evidence. Try the history command.\n")
    return 0


def parser():
    p = argparse.ArgumentParser(description="Evidence-backed release checks for ticket checkout")
    sub = p.add_subparsers(dest="command", required=True)
    for cmd, help_text in (("demo","Full before/after walkthrough"),
                           ("lab","Record an isolated checkout experiment"),
                           ("gate","Evaluate a candidate and promote only a pass to local staging"),
                           ("preview","One smoke check, never promotes")):
        s = sub.add_parser(cmd, help=help_text)
        if cmd != "demo":
            s.add_argument("config", type=Path, nargs="?", default=lab.INFRA)
            s.add_argument("--base", help="Git base hash for shop/infra.json")
        if cmd != "preview":
            g = s.add_mutually_exclusive_group(required=cmd != "demo")
            g.add_argument("--live", action="store_true", help="Use Hindsight")
            g.add_argument("--offline", action="store_true", help="Use local rehearsal memory")
        if cmd in ("gate", "demo"):
            s.add_argument("--ai", action="store_true", help="Also use Groq with --live")
        if cmd == "gate":
            s.add_argument("--require", help="Require a specific recalled failure ID")
        if cmd == "demo":
            s.add_argument("--interactive", action="store_true", help="Pause before each step")
            s.add_argument("--shoppers", type=int, default=4, choices=range(4, 11), metavar="4..10")
        if cmd == "lab":
            s.add_argument("--shoppers", type=int, default=4, choices=range(1, 33), metavar="1..32")
    sub.add_parser("history", help="Last 15 local decision receipts")
    sub.add_parser("setup", help="Configure Hindsight Cloud privately on this computer")
    return p


def main():
    p = parser()
    args = p.parse_args()
    if getattr(args, "ai", False) and not args.live:
        p.error("--ai requires --live")
    if args.command == "setup":
        return setup()
    if args.command == "history":
        return history()
    if args.command == "demo":
        return demo(args)
    if getattr(args, "live", False):
        settings()
    args.announce = ui.announce
    r = engine.process(args)
    ui.result(r)
    return engine.CODES[r["decision"]]


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    try:
        sys.exit(main())
    except RuntimeError as err:
        print(err, file=sys.stderr)
        sys.exit(3)
    except (ValueError, OSError, EOFError, KeyError, TypeError, KeyboardInterrupt) as err:
        print(f"REVIEW  {type(err).__name__}. Check setup, file access and arguments.", file=sys.stderr)
        sys.exit(3)
