"""
Build the Overleaf-ready bundle for the FOLLOW-ON paper.

Unlike the flagship's older latex/ build (which pulled figures from scattered
code/*/outputs/ directories), papers/followon/latex/ is already self-contained
(figures/tables/sections/references.bib all live inside it) -- this script
copies the whole tree into build/ and zips it, verifying every \\input and
\\includegraphics reference resolves inside the bundle before zipping, the same
integrity check the flagship's bundle builder performs.

Output (throwaway build artifact, gitignored under build/):
  build/followon_overleaf/            unpacked bundle
  build/followon_overleaf_bundle.zip  the upload zip

Run: python3 code/scripts/build_followon_overleaf_bundle.py
"""
from __future__ import annotations

import re
import shutil
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LATEX = REPO / "papers" / "followon" / "latex"
SECTIONS_SRC = LATEX / "sections"
TABLES_SRC = LATEX / "tables"
FIGURES_SRC = LATEX / "figures"

BUILD = REPO / "build"
BUNDLE = BUILD / "followon_overleaf"
ZIP_PATH = BUILD / "followon_overleaf_bundle.zip"

README = """\
FOLLOW-ON PAPER -- Overleaf upload bundle
==========================================

Companion paper to the flagship Hormuz 2026 study (see
build/flagship_overleaf_bundle.zip / build/flagship_jcm_submission.zip in the
same repository for the companion manuscript).

This is a self-contained Overleaf-upload bundle. Upload the whole zip to a
new Overleaf project (New Project -> Upload Project) and it compiles with no
external dependencies beyond a standard TeXLive (elsarticle + natbib, both
present on Overleaf by default).

NOT COMPILE-VERIFIED IN THIS ENVIRONMENT. This bundle was assembled in an
environment with no LaTeX toolchain (no pdflatex/bibtex available). Every
\\input, \\includegraphics, and \\cite target was verified to RESOLVE by a
grep-based cross-check against the bundle contents and references.bib, and
brace-balance / stray-markdown sweeps were run on every .tex file -- but the
PDF itself has never been rendered. Compile on Overleaf and confirm before
using for anything (review, submission, or otherwise). This mirrors the
flagship bundle's own "not compile-verified" note.

FLAGGED, NOT SETTLED: the author list in main.tex is a placeholder (reused
from the flagship paper) -- the source markdown draft this manuscript was
built from carries no author block. Confirm or revise the author/affiliation
block in main.tex before any submission use.

Compile sequence (Overleaf does this automatically; locally run):

    pdflatex main
    bibtex   main
    pdflatex main
    pdflatex main

CONTENTS.
  main.tex          -- document class elsarticle[preprint,12pt], JCM target
  das.tex            -- data availability statement
  highlights.tex      -- Elsevier highlights (not included in \\input chain;
                         upload separately to the journal system if required)
  references.bib      -- shared flagship methodology entries + new primary
                         sources for this program, each resolving to a
                         docs/verification/<bibkey>.md provenance file in the
                         source repository
  sections/*.tex       -- 9 sections (introduction through limitations)
  figures/*.pdf         -- 2 figures (Panama scatter, BAM dose timeline)
  tables/*.tex           -- 3 LaTeX table fragments (dose atlas, Panama
                           exposure set, BAM/Suez descriptive dose)

Every number in this manuscript traces to a committed, hashed artifact in the
source repository's results/exploratory/followon_scoping/ and
results/frozen/ directories -- see docs/paper_use_catalog.md for the full
provenance trail.
"""


def collect_refs(pattern: str) -> set[str]:
    names: set[str] = set()
    tex_files = [LATEX / "main.tex"] + sorted(SECTIONS_SRC.glob("*.tex"))
    pat = re.compile(pattern)
    for f in tex_files:
        if not f.is_file():
            continue
        for m in pat.finditer(f.read_text()):
            names.add(m.group(1))
    return names


def main() -> int:
    if BUNDLE.exists():
        shutil.rmtree(BUNDLE)
    BUILD.mkdir(exist_ok=True)
    (BUNDLE / "sections").mkdir(parents=True)
    (BUNDLE / "figures").mkdir()
    (BUNDLE / "tables").mkdir()

    for name in ("main.tex", "das.tex", "highlights.tex", "references.bib"):
        src = LATEX / name
        if src.is_file():
            shutil.copy2(src, BUNDLE / name)

    for src in sorted(SECTIONS_SRC.glob("*.tex")):
        shutil.copy2(src, BUNDLE / "sections" / src.name)
    for src in sorted(TABLES_SRC.glob("*.tex")):
        shutil.copy2(src, BUNDLE / "tables" / src.name)
    for src in sorted(FIGURES_SRC.glob("*.pdf")):
        shutil.copy2(src, BUNDLE / "figures" / src.name)

    (BUNDLE / "README.txt").write_text(README)

    # Integrity check: every \input{sections/...}, \input{tables/...}, and
    # \includegraphics{...} target referenced from main.tex/sections resolves
    # to a file actually copied into the bundle.
    input_refs = collect_refs(r"\\input\{([^}]+)\}")
    fig_refs = collect_refs(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")
    cite_refs = collect_refs(r"\\cite[tp]?\{([^}]+)\}")
    cite_keys = set()
    for group in cite_refs:
        cite_keys.update(k.strip() for k in group.split(","))

    missing = []
    for ref in input_refs:
        if not (BUNDLE / f"{ref}.tex").is_file():
            missing.append(f"\\input{{{ref}}}")
    for ref in fig_refs:
        name = Path(ref).name
        if not (BUNDLE / "figures" / name).is_file():
            missing.append(f"\\includegraphics{{{ref}}}")

    bib_text = (BUNDLE / "references.bib").read_text()
    bib_keys = set(re.findall(r"^@\w+\{([a-zA-Z0-9_]+),", bib_text, flags=re.M))
    missing_cites = sorted(cite_keys - bib_keys)

    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(BUNDLE.rglob("*")):
            if f.is_file():
                zf.write(f, f.relative_to(BUNDLE))

    print("=== Bundle manifest ===")
    total = 0
    for f in sorted(BUNDLE.rglob("*")):
        if f.is_file():
            sz = f.stat().st_size
            total += sz
            print(f"  {sz:>9,d}  {f.relative_to(BUNDLE)}")
    print(f"  {'-'*9}\n  {total:>9,d}  TOTAL (unpacked)")
    print(f"\n  zip: {ZIP_PATH.relative_to(REPO)}  ({ZIP_PATH.stat().st_size:,d} bytes)")
    print(f"  bundle dir: {BUNDLE.relative_to(REPO)}")

    if missing or missing_cites:
        print("\n*** SURFACE-AND-STOP: unresolved references ***")
        for m in missing:
            print(f"    MISSING FILE for {m}")
        for k in missing_cites:
            print(f"    MISSING BIB KEY: {k}")
        return 1
    print(f"\nAll {len(input_refs)} \\input, {len(fig_refs)} \\includegraphics, "
         f"and {len(cite_keys)} \\cite targets resolve. OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
