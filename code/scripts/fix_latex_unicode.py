"""
Make every flagship LaTeX .tex file pure ASCII so pdflatex compiles cleanly.

Context-aware: each line is split at the first UNESCAPED `%` into a code
part (typeset) and a comment part (ignored by TeX). Raw Unicode in the
code part is replaced with its LaTeX command (math glyphs wrapped in
dollar-math; section sign and umlaut become their text macros); raw
Unicode in the comment part is replaced with a legible ASCII rendering
(harmless either way, but the prompt wants the whole file ASCII-clean,
which also avoids any inputenc edge cases). Combining macron
(base+U+0304) is handled as a unit before the per-char maps.

Encoding-only: no numerical value or substantive content changes. The
math glyphs targeted are not already inside $...$ in any body line of this
manuscript (verified before writing this script), so wrapping in $...$ is
safe and does not double-nest math mode.

Idempotent: a second run is a no-op (no Unicode remains to replace).

Run: python3 code/scripts/fix_latex_unicode.py
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LATEX = REPO / "papers" / "flagship" / "latex"

CODE_MAP = {
    "Δ": r"$\Delta$", "β": r"$\beta$", "≈": r"$\approx$", "≥": r"$\geq$",
    "≤": r"$\leq$", "≲": r"$\lesssim$", "θ": r"$\theta$", "λ": r"$\lambda$",
    "η": r"$\eta$", "α": r"$\alpha$", "γ": r"$\gamma$", "ε": r"$\epsilon$",
    "ψ": r"$\psi$", "σ": r"$\sigma$", "×": r"$\times$", "−": r"$-$",
    "·": r"$\cdot$", "→": r"$\rightarrow$", "§": r"\S", "ü": r"\"{u}",
    "—": r"---", "–": r"--",
}
COMMENT_MAP = {
    "Δ": "Delta", "β": "beta", "≈": "approx", "≥": ">=", "≤": "<=",
    "≲": "<~", "θ": "theta", "λ": "lambda", "η": "eta", "α": "alpha",
    "γ": "gamma", "ε": "epsilon", "ψ": "psi", "σ": "sigma", "×": "x",
    "−": "-", "·": "*", "→": "->", "§": "Sec.", "ü": "ue",
    "—": "--", "–": "-",
}
MACRON = "̄"


def split_code_comment(line: str) -> tuple[str, str]:
    j = 0
    while j < len(line):
        if line[j] == "%" and (j == 0 or line[j - 1] != "\\"):
            return line[:j], line[j:]
        j += 1
    return line, ""


def apply_map(s: str, mapping: dict, code: bool) -> str:
    # combining macron: base+U+0304 -> $\bar{base}$ (code) or base+"-bar" (comment)
    if MACRON in s:
        if code:
            s = re.sub(r"(.)" + MACRON, lambda m: r"$\bar{" + m.group(1) + r"}$", s)
        else:
            s = re.sub(r"(.)" + MACRON, lambda m: m.group(1) + "-bar", s)
    for ch, repl in mapping.items():
        if ch in s:
            s = s.replace(ch, repl)
    return s


def fix_line(line: str) -> str:
    code, comment = split_code_comment(line)
    code = apply_map(code, CODE_MAP, code=True)
    comment = apply_map(comment, COMMENT_MAP, code=False)
    return code + comment


def main() -> int:
    files = [LATEX / "main.tex", LATEX / "appendix.tex"] + sorted((LATEX / "sections").glob("*.tex"))
    total = 0
    for f in files:
        orig = f.read_text(encoding="utf-8")
        fixed = "".join(fix_line(ln) for ln in orig.splitlines(keepends=True))
        n_before = sum(1 for ch in orig if ord(ch) > 127)
        n_after = sum(1 for ch in fixed if ord(ch) > 127)
        if fixed != orig:
            f.write_text(fixed, encoding="utf-8")
        rel = str(f.relative_to(LATEX))
        print(f"  {rel:28s} non-ASCII {n_before:3d} -> {n_after}")
        total += n_before
    print(f"\nTotal non-ASCII chars processed: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
