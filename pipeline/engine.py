"""Observe a change, recover evidence, pick tests and gate an isolated release."""
import hashlib
from datetime import datetime, timezone, timedelta
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import time

from . import lab, memory

ERRORS = (OSError, sqlite3.Error, TypeError, ValueError, subprocess.SubprocessError,
          SyntaxError, RecursionError, memory.Unavailable)
CODES = {"ALLOW": 0, "BLOCK": 2, "REVIEW": 3, "RECORDED": 0, "PREVIEW": 0}


def fresh(items):
    now = datetime.now(timezone.utc)
    return [e for e in items if -timedelta(minutes=5) <= now - datetime.fromisoformat(e.at)
            <= timedelta(days=30)]


def recall(store, pool, required):
    for delay in (0, 1, 2, 4):
        if delay:
            time.sleep(delay)
        items = fresh(store.recall(pool))
        if not required or any(i.id == required and i.outcome == "failed" for i in items):
            return items
    raise memory.Unavailable("The requested incident was not recalled. Check bank and indexing.")


def select(items, pool):
    # Bound cost and preserve the highest observed failing concurrency.
    failures = [e for e in items if e.outcome == "failed" and e.shoppers > 1]
    failures.sort(key=lambda e: (-e.shoppers, abs(e.pool - pool)))
    return failures


def process(args):
    mode, path = args.command, args.config
    record = lab.context(path, args.base)
    record.update(mode=mode, backend=("Disabled" if mode == "preview" else
                  "Hindsight" if args.live else "SQLite rehearsal"),
                  pool=None, checks=[], evidence=[], saved=False, promoted=False,
                  decision="REVIEW", reason="Checks incomplete.", plan=[])
    home = lab.state()
    store = None

    def finish(decision, reason):
        record.update(decision=decision, reason=reason)
        lab.write_json(home / "runs" / (record["id"] + ".json"), record)
        lab.write_json(home / "latest.json", record)
        return record

    def learn(status, n=0, served=0):
        item = memory.Lesson(record["id"], record["at"], record["commit"],
                             record["before"], record["pool"] or 0, status, n, served, mode)
        store.retain(item)
        record["saved"] = True

    with tempfile.TemporaryDirectory() as folder:
        artifact = Path(folder) / "checkout.pyz"
        try:
            if mode != "preview":
                store = memory.Hindsight() if args.live else memory.Offline()
            try:
                if path.stat().st_size > 1024:
                    raise ValueError
                pool = lab.capacity(path.read_text(encoding="utf-8-sig"))
                record["pool"] = pool
                record["sha256"] = lab.build(artifact, pool)
            except (SyntaxError, ValueError, OSError, RecursionError):
                note = "Build failed. Check the service and integer pool (1 to 64)."
                if store:
                    try:
                        learn("build_failed")
                    except ERRORS:
                        note += " Memory write unconfirmed."
                return finish("BLOCK", note)

            if mode == "lab":
                waves = [args.shoppers]
            elif mode == "preview":
                waves = [1]
            else:
                items = recall(store, pool, args.require)
                failures = select(items, pool)
                if args.require:
                    failures.sort(key=lambda i: i.id != args.require)
                others = [e for e in items if e not in failures]
                top = failures[:5] + others[:3]
                record["evidence"] = [e.id for e in top]
                record["build_failures"] = sum(i.outcome == "build_failed" for i in items)
                passed = [i for i in others if i.outcome == "passed"]
                risk_wave = max((i.shoppers for i in failures), default=1)
                waves = sorted({1, risk_wave})
                if failures:
                    match = next(e for e in failures if e.shoppers == risk_wave)
                    record["incident"] = match.id
                    record["prior"] = match.summary()
                    record["forecast"] = max(0, risk_wave - pool)
                    record["recovery"] = next((i.id for i in passed if i.pool == pool
                                                and i.shoppers >= risk_wave), None)
                if args.ai:
                    try:
                        record["advice"] = memory.suggest(pool, top)
                        waves = sorted(set(waves + [record["advice"]["wave"]]))
                    except memory.Unavailable as exc:
                        record["advice_error"] = str(exc)
            record["plan"] = waves
            if getattr(args, "announce", None):
                args.announce(record)
            for n in waves:
                record["checks"].append(lab.wave(artifact, n))
            worst = next((c for c in reversed(record["checks"]) if c["missed"]),
                         record["checks"][-1])
            missed = worst["missed"]
            if mode == "preview":
                return finish("PREVIEW", "Single checkout only. No release or memory write.")
            if mode == "gate" and not missed and record.get("advice_error"):
                return finish("REVIEW", record["advice_error"])
            if mode == "gate" and not missed and not record.get("incident"):
                return finish("REVIEW", "No recent failed burst recalled. Run the lab or inspect the bank.")
            verified_bytes = artifact.read_bytes()
            if hashlib.sha256(verified_bytes).hexdigest() != record["sha256"]:
                return finish("BLOCK", "Artifact changed after testing.")
            try:
                learn("failed" if missed else "passed", worst["shoppers"], worst["served"])
            except ERRORS:
                if missed:
                    return finish("BLOCK", "Checkout failed. Memory write unconfirmed.")
                return finish("REVIEW", "Memory write unconfirmed. Check the bank before retrying.")
            if mode == "lab":
                return finish("RECORDED", "Isolated test only. No release.")
            if missed:
                return finish("BLOCK", f"{missed} checkout(s) missed. Restore capacity and retest.")
            # Separate rehearsal and live slots. Only this path can advance the pointer.
            target = home / ("live" if args.live else "offline") / "checkout.pyz"
            lab.atomic(target, verified_bytes)
            record["promoted"] = True
            return finish("ALLOW", "Checks passed. Local staging artifact updated.")
        except memory.Unavailable as exc:
            return finish("REVIEW", str(exc))
        except ERRORS as exc:
            return finish("REVIEW", f"{type(exc).__name__} during checks. Inspect configuration.")
