"""
Orchestrator: run all 12 commodity acquisitions.

Usage:
  python3 code/01_acquire/commodities/acquire_all.py

Each individual fetcher is also runnable standalone. The orchestrator runs
them in dependency-free order, capturing per-fetcher exit status, and
prints a summary table at the end.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Order chosen to front-load the high-availability FRED series so any
# surface-and-stop on a settlement-proxy series doesn't block the rest.
SCRIPTS = [
    "brent.py",
    "wti.py",
    "henry_hub.py",
    "diesel.py",
    "gold.py",
    "ttf.py",
    "cbot_wheat.py",
    "jkm.py",
    "iron_ore.py",
    "urea_egypt.py",
    "ammonia_me.py",
    "naphtha.py",
]


def main() -> int:
    results: dict[str, int] = {}
    for s in SCRIPTS:
        print(f"\n=== {s} ===")
        rc = subprocess.call(["python3", str(HERE / s)], cwd=str(HERE))
        results[s] = rc
    print("\n=== Summary ===")
    n_ok = sum(1 for rc in results.values() if rc == 0)
    n_fail = sum(1 for rc in results.values() if rc != 0)
    for s, rc in results.items():
        status = "OK" if rc == 0 else f"FAIL rc={rc}"
        print(f"  {s:24s}  {status}")
    print(f"\n{n_ok}/{len(SCRIPTS)} succeeded, {n_fail} failed/surfaced.")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
