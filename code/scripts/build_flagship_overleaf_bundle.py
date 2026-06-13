"""
Build the Overleaf-ready bundle for the FLAGSHIP paper.

The flagship LaTeX (papers/flagship/latex/) references figures by bare
filename, resolved through \\graphicspath which points at the in-repo
code/.../outputs/ directories plus a local figures/ dir. Overleaf has no
access to the code/ tree, so the bundle physically copies every wired
figure PDF into a bundle-local figures/ directory and rewrites the
bundle's main.tex \\graphicspath to {figures/} only.

Two bundle-only main.tex rewrites (the in-repo main.tex is NOT modified):
  1. \\graphicspath{...} -> {figures/}   (bundle-local figure paths win)
  2. \\bibliographystyle{aer} -> {plainnat}
     aer.bst is an AEA-distributed style not present in standard Overleaf
     TeXLive; plainnat ships with the natbib package (already loaded) and
     is the always-available author-year analog. The repo keeps aer for
     the submission target; the PI substitutes aer.bst at submission.

Output (throwaway build artifact, gitignored under build/):
  build/flagship_overleaf/            unpacked bundle
  build/flagship_overleaf_bundle.zip  the upload zip

Run: python3 code/scripts/build_flagship_overleaf_bundle.py
"""
from __future__ import annotations

import re
import shutil
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LATEX = REPO / "papers" / "flagship" / "latex"
SECTIONS_SRC = LATEX / "sections"

BUILD = REPO / "build"
BUNDLE = BUILD / "flagship_overleaf"
ZIP_PATH = BUILD / "flagship_overleaf_bundle.zip"

# Source directories searched (in priority order) for each wired figure.
FIGURE_SEARCH_DIRS = [
    LATEX / "figures",
    REPO / "code" / "08_cross_commodity" / "outputs",
    REPO / "code" / "09_structural" / "outputs",
    REPO / "code" / "10_fx" / "outputs",
    REPO / "code" / "05_figures",
]


def find_figure(name: str) -> Path | None:
    for d in FIGURE_SEARCH_DIRS:
        candidate = d / name
        if candidate.is_file():
            return candidate
    return None


def collect_includegraphics() -> set[str]:
    """Every \\includegraphics{...} filename across main.tex + sections + appendix."""
    names: set[str] = set()
    tex_files = [LATEX / "main.tex", LATEX / "appendix.tex"]
    tex_files += sorted(SECTIONS_SRC.glob("*.tex"))
    pat = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")
    for f in tex_files:
        if not f.is_file():
            continue
        for m in pat.finditer(f.read_text()):
            names.add(Path(m.group(1)).name)  # strip any path, keep filename
    return names


def rewrite_main_tex(text: str) -> str:
    # 1. graphicspath -> {figures/} only
    text = re.sub(
        r"\\graphicspath\{.*?\}(?=\s*\n)",
        r"\\graphicspath{{figures/}}",
        text,
        count=1,
        flags=re.DOTALL,
    )
    # 2. bibliographystyle aer -> plainnat
    text = text.replace(r"\bibliographystyle{aer}", r"\bibliographystyle{plainnat}")
    return text


README = """\
FLAGSHIP PAPER — Overleaf upload bundle
=======================================

This is a self-contained Overleaf-upload bundle. Upload the whole zip to
a new Overleaf project (New Project -> Upload Project) and it compiles
with no external dependencies.

DRAFT MODE IS OFF (clean read). The \\toggletrue{draftmode} line in main.tex
is commented, so \\claimref{...} catalog annotations and \\todo{...} markers
render EMPTY. The PDF is a straight-through read with no inline apparatus. To
turn draft annotations back ON, open main.tex and uncomment:

    %\\toggletrue{draftmode}     % uncomment for draft-mode annotations

WATERMARK NOTE. main.tex still loads the draftwatermark package and prints a
faint gray "DRAFT --- SKELETON" watermark across pages (independent of the
draftmode toggle above). It does not impede reading; remove the draftwatermark
\\usepackage + \\SetWatermark* lines for a watermark-free PDF.

KNOWN-UNFINISHED. The five appendix sections (Phase 0 verification, Data
sources, Wild-cluster bootstrap audit, Structural model derivation, Replication
package overview) are intentional stubs: section headings with empty bodies
(their \\todo content notes render empty in draft-mode-OFF). They are
expected-empty, not an error.

Compile sequence (Overleaf does this automatically; locally run):

    pdflatex main
    bibtex   main
    pdflatex main
    pdflatex main

BIBLIOGRAPHY STYLE NOTE. This bundle uses \\bibliographystyle{plainnat}
(ships with the natbib package, present in every Overleaf TeXLive). The
repository main.tex targets \\bibliographystyle{aer} for AEJ:Macro
submission; substitute aer.bst at submission time. The citation commands
(\\citet, \\citep, \\citealt) render identically under both styles.

FIGURES. All figure PDFs are in figures/ and are referenced by bare
filename through \\graphicspath{{figures/}}.
"""


def main() -> int:
    if BUNDLE.exists():
        shutil.rmtree(BUNDLE)
    (BUNDLE / "sections").mkdir(parents=True)
    (BUNDLE / "figures").mkdir()

    # main.tex (rewritten) + appendix.tex + references.bib
    main_src = (LATEX / "main.tex").read_text()
    (BUNDLE / "main.tex").write_text(rewrite_main_tex(main_src))
    shutil.copy2(LATEX / "appendix.tex", BUNDLE / "appendix.tex")
    shutil.copy2(LATEX / "references.bib", BUNDLE / "references.bib")

    # sections verbatim (they reference figures by bare filename)
    for src in sorted(SECTIONS_SRC.glob("*.tex")):
        shutil.copy2(src, BUNDLE / "sections" / src.name)

    # figures
    wired = sorted(collect_includegraphics())
    resolution: list[tuple[str, str]] = []
    missing: list[str] = []
    for name in wired:
        src = find_figure(name)
        if src is None:
            missing.append(name)
            resolution.append((name, "MISSING"))
            continue
        shutil.copy2(src, BUNDLE / "figures" / name)
        resolution.append((name, str(src.relative_to(REPO))))

    (BUNDLE / "README.txt").write_text(README)

    # integrity: every wired figure present in bundle/figures
    present = {p.name for p in (BUNDLE / "figures").glob("*.pdf")}
    unresolved = [n for n in wired if n not in present]

    # zip
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(BUNDLE.rglob("*")):
            if f.is_file():
                zf.write(f, f.relative_to(BUNDLE))

    # report
    print("=== Figure path resolution (includegraphics -> source) ===")
    for name, src in resolution:
        print(f"  {name:42s} <- {src}")
    print()
    print("=== Bundle manifest ===")
    total = 0
    for f in sorted(BUNDLE.rglob("*")):
        if f.is_file():
            sz = f.stat().st_size
            total += sz
            print(f"  {sz:>9,d}  {f.relative_to(BUNDLE)}")
    print(f"  {'-'*9}")
    print(f"  {total:>9,d}  TOTAL (unpacked)")
    print(f"\n  zip: {ZIP_PATH.relative_to(REPO)}  ({ZIP_PATH.stat().st_size:,d} bytes)")
    print(f"  bundle dir: {BUNDLE.relative_to(REPO)}")

    if unresolved:
        print("\n*** SURFACE-AND-STOP: wired figures NOT present in bundle ***")
        for n in unresolved:
            print(f"    {n}")
        return 1
    print("\nAll wired figures resolve to a file in the bundle. OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
