"""
Pre-§15.4 catalog migration: retroactively apply the scope column.

For every catalog section that pre-dates CLAUDE.md §15.4 (i.e. that doesn't
already carry a `| scope |` first column), this script:
  - prepends `| scope ` to the section's header line
  - prepends `|---|` to the section's separator line
  - prepends `| <scope_value> ` to each data row based on the classification
    table embedded below

Classification table is row-by-claim_id (override) on top of section-by-default.

Touches only the scope column. Does NOT modify any other field. Does NOT
add or delete any row. Does NOT touch post-§15.4 sections (Flagship Phase
2+3, Flagship Phase 1) which already carry the scope column. Does NOT
touch the "Inventory cross-check" section (different 3-column schema, not
a catalog data table).

Run: python3 code/scripts/migrate_catalog_scope.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

CATALOG = Path("docs/paper_use_catalog.md")

# Section-level defaults (key = exact section heading text).
SECTION_DEFAULT: dict[str, str] = {
    "Headline claims (what the paper will lead with)": "paper1-frozen",
    "Supporting evidence claims": "paper1-frozen",
    "Robustness claims": "paper1-frozen",
    "Report material — Figures (Session 5.5)": "paper1-frozen",
    "Report material — Tables (Session 5.5)": "paper1-frozen",
    "Methodological claims (Appendix C / replication framework)": "paper1-frozen",
    "Readiness experiments (Session 7.1)": "paper1-frozen",
    "Pending claims (require artifacts not yet produced)": "paper1-frozen",
    "Session 7.4 additions": "paper1-frozen",
    "Session 2 (post-7.11) — Items 2 and 3 bootstrap experiments (surface-and-stop)": "archived",
    "Session 2.5 — Items 2 and 3 retry with corrected (regmat-row) bootstrap": "paper1-frozen",
}

# Per-claim_id overrides — apply to specific rows regardless of section default.
ROW_OVERRIDE: dict[str, str] = {
    # SHARED — backing artifact / claim used by both Paper 1 and the flagship
    "headline_chokepoint_collapse_quantification": "shared",
    "trapped_vessel_index": "shared",
    "xt_definition": "shared",
    "transit_process_event_definition": "shared",
    "exp8b_block_bootstrap_regmat_distribution": "shared",
    "gfw_hormuz_daily_unique_mmsi": "shared",
    "brent_term_structure_daily": "shared",
    # ARCHIVED — Romano-Wolf / FWER apparatus or superseded buggy versions
    "exp8_block_bootstrap_distribution": "archived",
    "exp9_romano_wolf_pvalues": "archived",
    "exp9b_romano_wolf_pvalues_corrected": "archived",
    "exp9c_romano_wolf_visible_family": "archived",
    "exp9d_bh_fdr_visible_family": "archived",
    "bh_fdr_correction_visible_family": "archived",
}

# Sections to skip entirely (different schema or already scoped).
SKIP_SECTIONS = {
    "Schema",
    "Inventory cross-check (Session 4.12 baseline)",
    # Post-§15.4 sections already scoped (these don't need migration):
    "Flagship Phase 2+3 — PRELIMINARY cross-sectional dose-response (Session 2026-05-24)",
    "Flagship Phase 1 — commodity price acquisition (Session 2026-05-24)",
    # No section heading: process rule etc.
    "Process rule (CLAUDE.md §14.1)",
}


def classify(claim_id: str, section: str) -> str:
    return ROW_OVERRIDE.get(claim_id, SECTION_DEFAULT.get(section, "paper1-frozen"))


def is_header_row(line: str) -> bool:
    r"""Header row first cell is exactly `claim_id` or backticked `\`claim_id\``."""
    if not line.startswith("| "):
        return False
    first = line.split("|")[1].strip()
    return first in ("claim_id", "`claim_id`")


def is_separator(line: str) -> bool:
    if not line.startswith("|"):
        return False
    inside = line[1:-1] if line.endswith("|") else line[1:]
    cells = [c.strip() for c in inside.split("|")]
    if not cells:
        return False
    return all(set(c) <= set("-:") for c in cells)


def is_data_row(line: str) -> tuple[bool, str | None]:
    """Return (is_data, claim_id) for a catalog data row."""
    if not line.startswith("| "):
        return False, None
    cells = [c.strip() for c in line.split("|")[1:-1]]
    if not cells or len(cells) < 8:
        return False, None
    first = cells[0]
    if first in ("Field", "Artifact"):
        return False, None
    if set(first) <= set("-:"):
        return False, None
    if first in ("scope", "claim_id"):
        return False, None
    if first.startswith("`") and first.endswith("`") and re.match(r"^`[a-z_]+`$", first):
        # Backticked field-name header (`\`claim_id\``) — already handled by is_header_row
        if first == "`claim_id`":
            return False, None
    if first in ("flagship", "shared", "paper1-frozen", "archived"):
        return False, None  # already scoped
    return True, first.strip("`")


def main() -> int:
    text = CATALOG.read_text()
    lines = text.splitlines(keepends=False)

    current_section: str | None = None
    in_skip = False
    out_lines = []
    migrated = []

    for ln_idx, line in enumerate(lines, start=1):
        if line.startswith("## "):
            current_section = line[3:].strip()
            in_skip = current_section in SKIP_SECTIONS
            out_lines.append(line); continue
        if in_skip or current_section is None:
            out_lines.append(line); continue

        if is_header_row(line):
            # `| claim_id | ... |`  →  `| scope | claim_id | ... |`
            new_line = "| scope " + line
            out_lines.append(new_line); continue
        if is_separator(line):
            new_line = "|---" + line
            out_lines.append(new_line); continue
        ok, cid = is_data_row(line)
        if ok and cid is not None:
            scope = classify(cid, current_section)
            new_line = f"| {scope} " + line
            out_lines.append(new_line)
            migrated.append({"section": current_section, "claim_id": cid, "scope": scope})
            continue
        out_lines.append(line)

    new_text = "\n".join(out_lines) + ("\n" if text.endswith("\n") else "")
    CATALOG.write_text(new_text)

    from collections import Counter
    by_scope = Counter(m["scope"] for m in migrated)
    print(f"Migrated {len(migrated)} unscoped catalog rows:")
    print(f"  shared        : {by_scope['shared']}")
    print(f"  paper1-frozen : {by_scope['paper1-frozen']}")
    print(f"  flagship      : {by_scope['flagship']}")
    print(f"  archived      : {by_scope['archived']}")
    print()
    last = None
    for m in migrated:
        if m["section"] != last:
            print(f"\n  [{m['section']}]")
            last = m["section"]
        print(f"    {m['scope']:14s}  {m['claim_id']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
