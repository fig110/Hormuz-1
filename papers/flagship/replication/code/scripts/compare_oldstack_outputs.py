"""Compare old-stack (numpy 1.x) regenerated outputs vs committed outputs.

One concern: read every regenerated CSV/TXT under a SCRATCH copy of the
replication package's outputs/ dirs and diff it, value-by-value, against the
committed counterpart in this repo. Classify each file:

  EXACT-MATCH      byte-identical (or every numeric token equal to full precision)
  LAST-DIGIT-DRIFT numbers differ only at floating-point noise (rel <= 1e-9) OR
                   the file is a seeded-bootstrap p-value table whose only diffs
                   are in p-value columns (expected if PCG64 stream differs);
                   reports the max abs delta observed
  STRUCTURAL-DIFF  a DETERMINISTIC number differs by more than 1e-6 relative
                   in a non-p-value field (or a non-numeric token differs)

Usage:
  python3 compare_oldstack_outputs.py <committed_repl_root> <scratch_repl_root>

Prints a per-file classification table and an overall verdict line.
No files are written; this is read-only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# Relative tolerance separating floating-point noise from a structural change.
REL_NOISE = 1e-9        # below this: last-digit drift
REL_STRUCT = 1e-6       # above this in a deterministic field: structural diff

# Output subdirs of the package that hold regenerated artifacts.
OUTPUT_DIRS = [
    "code/08_cross_commodity/outputs",
    "code/09_structural/outputs",
    "code/10_fx/outputs",
]

# Columns (CSV) that are seeded-bootstrap p-values — drift here is expected.
PVALUE_COLS = {
    "p_wild", "p_wcr_audit", "p_wildboottest", "p_wcu_agent",
    "p", "pval", "p_value",
}

NUM_RE = re.compile(r"[-+]?\d*\.\d+(?:[eE][-+]?\d+)?|[-+]?\d+(?:[eE][-+]?\d+)?")


def rel_delta(a: float, b: float) -> float:
    if a == b:
        return 0.0
    denom = max(abs(a), abs(b))
    if denom == 0.0:
        return abs(a - b)
    return abs(a - b) / denom


def compare_csv(committed: Path, scratch: Path):
    """Return (classification, max_pval_delta, max_det_delta, notes)."""
    ctext = committed.read_text().splitlines()
    stext = scratch.read_text().splitlines()
    if len(ctext) != len(stext):
        return "STRUCTURAL-DIFF", 0.0, 0.0, f"row count {len(ctext)} vs {len(stext)}"

    header = ctext[0].split(",")
    pcol_idx = {i for i, h in enumerate(header) if h.strip() in PVALUE_COLS}

    max_pval_delta = 0.0
    max_det_delta = 0.0
    struct_hits = []

    for r, (cl, sln) in enumerate(zip(ctext, stext)):
        cf = cl.split(",")
        sf = sln.split(",")
        if len(cf) != len(sf):
            return "STRUCTURAL-DIFF", max_pval_delta, max_det_delta, f"col count row {r}"
        for j, (cv, sv) in enumerate(zip(cf, sf)):
            cv, sv = cv.strip(), sv.strip()
            if cv == sv:
                continue
            # try numeric
            try:
                a, b = float(cv), float(sv)
            except ValueError:
                # non-numeric token differs -> structural
                return "STRUCTURAL-DIFF", max_pval_delta, max_det_delta, \
                    f"token row {r} col {header[j] if j < len(header) else j}: {cv!r} vs {sv!r}"
            d = abs(a - b)
            rd = rel_delta(a, b)
            if j in pcol_idx:
                max_pval_delta = max(max_pval_delta, d)
            else:
                max_det_delta = max(max_det_delta, d)
                if rd > REL_STRUCT:
                    struct_hits.append(
                        f"row {r} col {header[j] if j < len(header) else j}: "
                        f"{cv} vs {sv} (rel {rd:.2e})")

    if struct_hits:
        return "STRUCTURAL-DIFF", max_pval_delta, max_det_delta, "; ".join(struct_hits[:3])
    if max_pval_delta == 0.0 and max_det_delta == 0.0:
        return "EXACT-MATCH", 0.0, 0.0, ""
    # only p-value drift and/or sub-noise deterministic wobble
    note = []
    if max_pval_delta > 0:
        note.append(f"p-value max|Δ|={max_pval_delta:.2e}")
    if max_det_delta > 0:
        note.append(f"det max|Δ|={max_det_delta:.2e} (rel<={REL_STRUCT:g})")
    return "LAST-DIGIT-DRIFT", max_pval_delta, max_det_delta, "; ".join(note)


def compare_txt(committed: Path, scratch: Path):
    """Diff numeric tokens in a free-text report; non-numeric text must match."""
    clines = committed.read_text().splitlines()
    slines = scratch.read_text().splitlines()
    if len(clines) != len(slines):
        return "STRUCTURAL-DIFF", 0.0, 0.0, f"line count {len(clines)} vs {len(slines)}"

    max_det_delta = 0.0
    struct_hits = []
    for r, (cl, sl) in enumerate(zip(clines, slines)):
        if cl == sl:
            continue
        # strip numbers, compare skeleton
        cskel = NUM_RE.sub("#", cl)
        sskel = NUM_RE.sub("#", sl)
        if cskel != sskel:
            return "STRUCTURAL-DIFF", 0.0, max_det_delta, \
                f"line {r} text differs: {cl!r} vs {sl!r}"
        cn = [float(x) for x in NUM_RE.findall(cl)]
        sn = [float(x) for x in NUM_RE.findall(sl)]
        for a, b in zip(cn, sn):
            d = abs(a - b)
            max_det_delta = max(max_det_delta, d)
            if rel_delta(a, b) > REL_STRUCT:
                struct_hits.append(f"line {r}: {a} vs {b}")
    if struct_hits:
        return "STRUCTURAL-DIFF", 0.0, max_det_delta, "; ".join(struct_hits[:3])
    if max_det_delta == 0.0:
        return "EXACT-MATCH", 0.0, 0.0, ""
    return "LAST-DIGIT-DRIFT", 0.0, max_det_delta, f"det max|Δ|={max_det_delta:.2e}"


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: compare_oldstack_outputs.py <committed_root> <scratch_root>")
        return 2
    committed_root = Path(sys.argv[1]).resolve()
    scratch_root = Path(sys.argv[2]).resolve()

    rows = []
    for od in OUTPUT_DIRS:
        cdir = committed_root / od
        sdir = scratch_root / od
        for cf in sorted(cdir.iterdir()):
            if cf.suffix.lower() not in {".csv", ".txt"}:
                continue
            sf = sdir / cf.name
            rel = f"{od}/{cf.name}"
            if not sf.exists():
                rows.append((rel, "MISSING-IN-SCRATCH", ""))
                continue
            if cf.suffix.lower() == ".csv":
                cls, pd_, dd_, note = compare_csv(cf, sf)
            else:
                cls, pd_, dd_, note = compare_txt(cf, sf)
            rows.append((rel, cls, note))

    width = max(len(r[0]) for r in rows)
    print(f"{'FILE'.ljust(width)}  CLASSIFICATION      NOTE")
    print("-" * (width + 40))
    counts = {}
    for rel, cls, note in rows:
        counts[cls] = counts.get(cls, 0) + 1
        print(f"{rel.ljust(width)}  {cls.ljust(18)}  {note}")

    print("\nSUMMARY:", ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    if counts.get("STRUCTURAL-DIFF", 0) > 0 or counts.get("MISSING-IN-SCRATCH", 0) > 0:
        print("VERDICT: STRUCTURAL-DIFF present -> SURFACE-AND-STOP")
        return 1
    if counts.get("LAST-DIGIT-DRIFT", 0) > 0:
        print("VERDICT: deterministic numbers match; only last-digit/p-value drift")
        return 0
    print("VERDICT: EVERYTHING EXACT-MATCH across the major-version delta")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
