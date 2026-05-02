"""
Gate 5: Submission readiness check.
Runs automatically via /gate5 slash command.

Criteria (PAP §13, target Week 44):
  G5.1  Every \\cite{key} in paper/ has docs/verification/<key>.md with required fields
  G5.2  All human-only sections have "# human-reviewed: <date>" markers
  G5.3  Environment lockfile exists and is complete
  G5.4  make all runs (or at minimum: dry-run passes)
  G5.5  Referee report exists with rejection-level concerns addressed
  G5.6  PAP pre-registration status documented
"""

import sys
import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PAPER = REPO / "paper"
VERIFICATION = REPO / "docs" / "verification"
DOCS = REPO / "docs"

HUMAN_ONLY_PATTERNS = [
    r"#\s*theorem",
    r"#\s*proof",
    r"#\s*identification",
    r"#\s*abstract",
    r"#\s*introduction",
    r"#\s*conclusion",
]

VERIFICATION_REQUIRED_FIELDS = ["url:", "fetch_date:", "snippet:", "cited_by:"]


def check_g5_1():
    """Every \\cite{key} in paper/ has docs/verification/<key>.md."""
    failures = []
    if not PAPER.exists():
        return ["paper/ directory does not exist"]

    all_keys = set()
    for path in PAPER.rglob("*"):
        if path.suffix in {".tex", ".md"}:
            try:
                content = path.read_text(errors="replace")
                keys = re.findall(r"\\cite\{([^}]+)\}", content)
                for k in keys:
                    for key in k.split(","):
                        all_keys.add(key.strip())
            except Exception:
                pass

    for key in sorted(all_keys):
        vpath = VERIFICATION / f"{key}.md"
        if not vpath.exists():
            failures.append(f"\\cite{{{key}}}: docs/verification/{key}.md missing")
            continue
        content = vpath.read_text(errors="replace")
        for field in VERIFICATION_REQUIRED_FIELDS:
            if field not in content:
                failures.append(f"\\cite{{{key}}}: docs/verification/{key}.md missing field '{field}'")
        snippet_match = re.search(r"snippet:\s*(.+)", content)
        if snippet_match:
            snippet = snippet_match.group(1).strip().strip('"\'')
            word_count = len(snippet.split())
            if word_count > 15:
                failures.append(
                    f"\\cite{{{key}}}: snippet is {word_count} words (max 15)"
                )

    return failures


def check_g5_2():
    """Human-only sections must have human-reviewed markers."""
    failures = []
    if not PAPER.exists():
        return []

    for path in PAPER.rglob("*"):
        if path.suffix in {".tex", ".md"}:
            try:
                content = path.read_text(errors="replace")
                lines = content.splitlines()
                for i, line in enumerate(lines, 1):
                    for pattern in HUMAN_ONLY_PATTERNS:
                        if re.search(pattern, line, re.IGNORECASE):
                            context_block = "\n".join(lines[max(0, i-1):min(len(lines), i+10)])
                            if "human-reviewed:" not in context_block:
                                failures.append(
                                    f"{path.name}:{i} — section '{line.strip()[:60]}' "
                                    f"lacks '# human-reviewed: <date>' marker"
                                )
            except Exception:
                pass

    return failures


def check_g5_3():
    """Environment lockfile exists."""
    failures = []
    has_conda = (REPO / "environment.yml").exists()
    has_pyproject = (REPO / "pyproject.toml").exists()
    has_uv_lock = (REPO / "uv.lock").exists()
    has_req = (REPO / "requirements.txt").exists()

    if not (has_conda or (has_pyproject and has_uv_lock) or has_req):
        failures.append(
            "No environment lockfile found. Need environment.yml (conda) or "
            "pyproject.toml + uv.lock or requirements.txt"
        )

    if not (REPO / "Makefile").exists():
        failures.append("Makefile not found — 'make all' cannot run")

    return failures


def check_g5_4():
    """make all dry-run passes."""
    makefile = REPO / "Makefile"
    if not makefile.exists():
        return ["Makefile not found"]

    result = subprocess.run(
        ["make", "--dry-run", "all"],
        capture_output=True, text=True, cwd=str(REPO), timeout=60
    )
    if result.returncode != 0:
        lines = (result.stderr or result.stdout).splitlines()
        return [f"make --dry-run all failed: {l}" for l in lines[:5]]
    return []


def check_g5_5():
    """Referee report exists with rejection-level concerns addressed."""
    reports = sorted(REPO.glob("reports/referee_report_v*.md"))
    responses = sorted(REPO.glob("reports/referee_responses_v*.md"))

    failures = []
    if not reports:
        return ["reports/referee_report_v<n>.md not found — run referee-agent first"]
    if not responses:
        failures.append("reports/referee_responses_v<n>.md not found — human must write responses")

    latest_report = reports[-1].read_text(errors="replace")
    rejection_concerns = re.findall(
        r"##\s*Main concerns.*?(?=##|\Z)", latest_report, re.DOTALL
    )
    if rejection_concerns and responses:
        resp_content = responses[-1].read_text(errors="replace")
        numbered = re.findall(r"^\d+\.", rejection_concerns[0], re.MULTILINE)
        for i, _ in enumerate(numbered, 1):
            if f"Response to Main Concern {i}" not in resp_content and f"concern {i}" not in resp_content.lower():
                failures.append(f"Main concern {i} not addressed in referee_responses")

    return failures


def check_g5_6():
    """PAP pre-registration status documented."""
    reg_file = DOCS / "pap_registration.md"
    cover_note = PAPER / "cover_letter.md"

    if not reg_file.exists() and not cover_note.exists():
        return [
            "No PAP registration documented. Create docs/pap_registration.md "
            "with OSF/AEA registration number, OR note 'no external pre-registration' "
            "in paper/cover_letter.md"
        ]
    return []


def main():
    results = {}
    all_pass = True

    g5_1 = check_g5_1()
    results["G5.1 Citation provenance complete"] = ("FAIL", g5_1) if g5_1 else ("PASS", [])
    if g5_1:
        all_pass = False

    g5_2 = check_g5_2()
    results["G5.2 Human-only sections reviewed"] = ("FAIL", g5_2) if g5_2 else ("PASS", [])
    if g5_2:
        all_pass = False

    g5_3 = check_g5_3()
    results["G5.3 Environment lockfile exists"] = ("FAIL", g5_3) if g5_3 else ("PASS", [])
    if g5_3:
        all_pass = False

    g5_4 = check_g5_4()
    results["G5.4 make all passes (dry-run)"] = ("FAIL", g5_4) if g5_4 else ("PASS", [])
    if g5_4:
        all_pass = False

    g5_5 = check_g5_5()
    results["G5.5 Referee report + responses"] = ("FAIL", g5_5) if g5_5 else ("PASS", [])
    if g5_5:
        all_pass = False

    g5_6 = check_g5_6()
    results["G5.6 PAP registration documented"] = ("FAIL", g5_6) if g5_6 else ("PASS", [])
    if g5_6:
        all_pass = False

    print("\n=== GATE 5: SUBMISSION READINESS ===\n")
    for criterion, (status, details) in results.items():
        print(f"  {status}  {criterion}")
        for d in details:
            print(f"        → {d}")

    print()
    if all_pass:
        print("GATE 5: PASS — manuscript ready for submission")
        sys.exit(0)
    else:
        print("GATE 5: FAIL — address blockers above before external circulation")
        sys.exit(1)


if __name__ == "__main__":
    main()
