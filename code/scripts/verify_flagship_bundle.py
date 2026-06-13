r"""
Static verification of the regenerated flagship Overleaf bundle.

One concern: confirm the bundle's LaTeX is internally resolvable before the
PI uploads it. Checks, over main.tex + appendix.tex + sections/*.tex in the
built bundle (build/flagship_overleaf/):

  1. Every \cite/\citep/\citet/\citealt key resolves to an @entry in the
     bundle's references.bib.
  2. Brace balance per file (count of { vs }).
  3. \claimref count per file (informational; resolution to the catalog is a
     separate verifier check, not repeated here).

Read-only: this script does not modify the bundle. Exit 1 on any unresolved
citation or brace imbalance.

Run: python3 code/scripts/verify_flagship_bundle.py
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BUNDLE = REPO / "build" / "flagship_overleaf"

CITE_PAT = re.compile(r"\\cite[a-z]*\*?(?:\[[^\]]*\])*\{([^}]+)\}")
BIBKEY_PAT = re.compile(r"^@\w+\{([^,]+),", re.MULTILINE)
CLAIMREF_PAT = re.compile(r"\\claimref\{([^}]+)\}")


def tex_files() -> list[Path]:
    files = [BUNDLE / "main.tex", BUNDLE / "appendix.tex"]
    files += sorted((BUNDLE / "sections").glob("*.tex"))
    return [f for f in files if f.is_file()]


def main() -> int:
    bib_text = (BUNDLE / "references.bib").read_text()
    bibkeys = set(BIBKEY_PAT.findall(bib_text))

    cited: dict[str, list[str]] = {}
    claimrefs = 0
    brace_problems: list[str] = []

    for f in tex_files():
        text = f.read_text()
        for m in CITE_PAT.finditer(text):
            for key in m.group(1).split(","):
                cited.setdefault(key.strip(), []).append(f.name)
        claimrefs += len(CLAIMREF_PAT.findall(text))
        opens, closes = text.count("{"), text.count("}")
        status = "OK" if opens == closes else "IMBALANCE"
        if opens != closes:
            brace_problems.append(f"{f.name}: {{={opens} }}={closes}")
        print(f"  braces {status:9s} {f.name:24s} {{={opens} }}={closes}")

    unresolved = sorted(k for k in cited if k not in bibkeys)

    print(f"\n  bib @entries: {len(bibkeys)}")
    print(f"  distinct cite keys used: {len(cited)}")
    print(f"  total \\claimref calls: {claimrefs}")

    if unresolved:
        print("\n*** UNRESOLVED CITATIONS (no @entry in references.bib) ***")
        for k in unresolved:
            print(f"    {k}  (in {', '.join(sorted(set(cited[k])))})")
    else:
        print("\n  All cite keys resolve to a references.bib @entry. OK.")

    if brace_problems:
        print("\n*** BRACE IMBALANCES ***")
        for b in brace_problems:
            print(f"    {b}")

    return 1 if (unresolved or brace_problems) else 0


if __name__ == "__main__":
    raise SystemExit(main())
