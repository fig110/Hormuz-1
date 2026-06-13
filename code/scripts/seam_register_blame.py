r"""
Seam-map data extraction: per-section register composition by git blame.

One concern: produce the mechanical inputs for code/13_largeN/SEAM_MAP.md
section 2C (register inventory). It does NOT judge tone. It buckets each
non-blank prose line of each flagship section by the COMMIT that last touched
it, and maps that commit to one of three writing registers (plus a neutral
"mechanical" bucket for ASCII/compile fixes that do not bear a register):

  original   : confident-method drafting passes (skeleton + drafting-pass-*)
  path-A     : Path-A scale-back revision (7f75a50)
  concession : harder-concession honest-scope sessions (shapeB build 2-5)
  mechanical : ASCII/compile/figure-only commits (no register-bearing prose)

A section whose lines span MORE THAN ONE register is a tonal-collision
candidate: the PI reads it for one-voice continuity. The script reports the
register mix and the line ranges of each register block so the PI can find
where registers ADJOIN within a file.

Read-only. Run: python3 code/scripts/seam_register_blame.py
"""
from __future__ import annotations

import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SECTIONS = REPO / "papers" / "flagship" / "latex" / "sections"
ORDER = [
    "abstract", "introduction", "data", "identification",
    "results", "structural", "discussion", "conclusion",
]

# commit (short sha) -> register bucket
REGISTER = {
    "856afc7": "original",   # drafting-kickoff skeleton
    "eec802a": "original",   # drafting-pass-1 data + identification
    "5d20d08": "original",   # drafting-pass-2 results all subsections
    "2dd4426": "original",   # drafting-pass-3 structural
    "e46c0c9": "original",   # drafting-pass-4-completion future-work flags
    "2eed1e7": "original",   # drafting-pass-4 structural + discussion
    "c9d83bd": "original",   # drafting-pass-5 limitation framing
    "01bdb5f": "original",   # drafting-pass-6 intro + conclusion
    "71ec69b": "original",   # drafting-pass-6 intro + conclusion
    "5178603": "original",   # drafting-pass-7 FX
    "f2bce06": "mechanical",  # figure-1 script
    "7f75a50": "path-A",     # path-A-1 scale-back
    "ce18950": "mechanical",  # compile-fix ASCII
    "4f81260": "mechanical",  # compile-fix bbl
    "ec987c3": "concession",  # shapeB build-2 rescope
    "a37125a": "concession",  # shapeB build-3 housekeeping
    "1881427": "concession",  # shapeB build-4 harder concession
    "5ae8de8": "concession",  # shapeB build-5 lock
}


def blame(path: Path) -> list[tuple[int, str]]:
    """Return [(lineno, short_sha)] for each line, porcelain-parsed."""
    out = subprocess.run(
        ["git", "blame", "-l", "--", str(path)],
        cwd=REPO, capture_output=True, text=True, check=True,
    ).stdout
    rows = []
    for i, line in enumerate(out.splitlines(), start=1):
        sha = line.split(" ", 1)[0].lstrip("^")[:7]
        rows.append((i, sha))
    return rows


def line_is_prose(path: Path, lineno: int) -> bool:
    text = path.read_text().splitlines()
    raw = text[lineno - 1].strip()
    return bool(raw) and not raw.startswith("%")


def main() -> int:
    print(f"{'section':16s} {'registers':32s} composition")
    print("-" * 78)
    for name in ORDER:
        path = SECTIONS / f"{name}.tex"
        rows = blame(path)
        counts: dict[str, int] = {}
        blocks: list[tuple[str, int]] = []  # (register, lineno) for prose lines
        for lineno, sha in rows:
            if not line_is_prose(path, lineno):
                continue
            reg = REGISTER.get(sha, f"?{sha}")
            counts[reg] = counts.get(reg, 0) + 1
            blocks.append((reg, lineno))
        # register-bearing buckets only (exclude mechanical for the collision test)
        bearing = sorted(r for r in counts if r in {"original", "path-A", "concession"})
        comp = "  ".join(f"{r}:{counts[r]}" for r in sorted(counts))
        flag = "  <== MULTI-REGISTER" if len(bearing) > 1 else ""
        print(f"{name:16s} {','.join(bearing):32s} {comp}{flag}")
        # adjacency: show register transitions within the file (prose lines only)
        trans = []
        prev = None
        for reg, lineno in blocks:
            if reg in {"mechanical"}:
                continue
            if reg != prev:
                trans.append(f"L{lineno}:{reg}")
                prev = reg
        if len(bearing) > 1:
            print(f"{'':16s} transitions: {' -> '.join(trans)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
