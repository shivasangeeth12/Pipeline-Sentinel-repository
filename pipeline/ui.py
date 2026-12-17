"""Small terminal views. Plain text in logs and color when used interactively."""
import os
import sys

COLORS = {"ALLOW": "92", "BLOCK": "91", "REVIEW": "93", "PREVIEW": "96", "RECORDED": "96"}


def tint(value, color="96"):
    if not sys.stdout.isatty() or "NO_COLOR" in os.environ or os.getenv("TERM") == "dumb":
        return value
    if os.name == "nt" and not (os.getenv("WT_SESSION") or os.getenv("TERM_PROGRAM")):
        return value
    return f"\033[1;{color}m{value}\033[0m"


def announce(r):
    print(tint(f"  {r['id']}   /   {r['backend']}   /   {r['commit']}"))
    print(f"  Change     Database pool {r['before']} -> {r['pool']}  (base {r['origin']})")
    if r.get("incident"):
        print(f"  Recalled   {r['incident']}   /   {r['prior'].split('Database')[-1].split('.')[0]}")
        print(f"  Forecast   {r['forecast']} checkout(s) at risk in the largest replay")
        if r.get("recovery"):
            print("  Worked in  " + r["recovery"])
    if r.get("build_failures"):
        print("  Builds     Recalled failures:", r["build_failures"])
    if r.get("advice"):
        a = r["advice"]
        print(f"  Groq       {a['risk']} risk  /  {a['incident']}  /  {a['reason']}")
    if r.get("advice_error"):
        print("  Advice     " + r["advice_error"])
    print("  Test plan  " + " then ".join(str(i) for i in r["plan"]) + " shopper(s)", flush=True)


def result(r):
    if not r["plan"]:
        print(tint(f"  {r['id']}   /   {r['backend']}"))
    for check in r["checks"]:
        label = "PASS" if not check["missed"] else "FAIL"
        print("  " + tint(label, "92" if label == "PASS" else "91") +
              f"       {check['served']}/{check['shoppers']} served   |   {check['missed']} missed")
    if r["saved"]:
        print(f"  Retained   {r['id']}   /   {r['backend']}")
    print("  " + tint(r["decision"], COLORS[r["decision"]]) + "   " + r["reason"] + "\n")
