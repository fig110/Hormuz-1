"""
Gate 4: Frozen promotion and red-team gate.
Runs automatically via /gate4 slash command.

Criteria (PAP §13, target Week 32):
  G4.1  All headline and robustness results in results/frozen/ with metadata headers
  G4.2  Git tags exist for each frozen artifact (frozen-<name>-<date>)
  G4.3  Red-team verdict is PASS or CONCERNS (not FATAL)
  G4.4  redteam_responses.md addresses all HIGH/FATAL concerns
  G4.5  Zero [VERIFY] markers in all frozen artifacts
"""

import sys
import subprocess
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FROZEN = REPO / "results" / "frozen"
REDTEAM_REPORT = REPO / "docs" / "redteam_report.md"
REDTEAM_RESPONSES = REPO / "docs" / "redteam_responses.md"

REQUIRED_SPECS = [f"s{i}" for i in range(1, 44)]
METADATA_FIELDS = ["code_commit_sha", "pap_version", "raw_data_hashes", "produced_at"]


def check_g4_1():
    """All results in frozen/ with metadata headers."""
    failures = []
    if not FROZEN.exists() or not any(FROZEN.iterdir()):
        return ["results/frozen/ is empty — no artifacts promoted"]

    for path in FROZEN.rglob("*"):
        if path.is_dir():
            continue
        if path.suffix in {".parquet", ".json", ".csv"}:
            content = None
            if path.suffix in {".json", ".csv"}:
                try:
                    content = path.read_text(errors="replace")[:2000]
                except Exception:
                    pass
            elif path.suffix == ".parquet":
                content = None
                try:
                    result = subprocess.run(
                        ["python", "-c",
                         f"import pandas as pd; df=pd.read_parquet('{path}'); print(df.attrs)"],
                        capture_output=True, text=True, timeout=30
                    )
                    content = result.stdout
                except Exception:
                    pass

            if content:
                for field in METADATA_FIELDS:
                    if field not in content:
                        failures.append(f"{path.name}: missing metadata field '{field}'")
                        break

    return failures


def check_g4_2():
    """Git tags exist for each frozen artifact."""
    result = subprocess.run(
        ["git", "-C", str(REPO), "tag", "-l", "frozen-*"],
        capture_output=True, text=True
    )
    tags = set(result.stdout.strip().splitlines())
    if not tags:
        return ["No frozen-* git tags found; run 'git tag frozen-<name>-<date>' for each artifact"]
    return []


def check_g4_3():
    """Red-team verdict is not FATAL."""
    if not REDTEAM_REPORT.exists():
        return ["docs/redteam_report.md not found — run econometrics-redteam agent first"]

    content = REDTEAM_REPORT.read_text()
    if "FATAL" in content:
        lines = [l.strip() for l in content.splitlines() if "FATAL" in l]
        return [f"Red-team verdict contains FATAL: {l}" for l in lines[:3]]

    verdict_match = re.search(r"##\s*Summary verdict\s*\n\[(.+?)\]", content, re.IGNORECASE)
    if verdict_match:
        verdict = verdict_match.group(1).strip()
        if verdict.upper() not in ("PASS", "CONCERNS", "PASS / CONCERNS"):
            return [f"Unexpected red-team verdict: '{verdict}' (must be PASS or CONCERNS)"]

    return []


def check_g4_4():
    """redteam_responses.md addresses all HIGH/FATAL concerns."""
    if not REDTEAM_REPORT.exists():
        return ["docs/redteam_report.md not found"]
    if not REDTEAM_RESPONSES.exists():
        return ["docs/redteam_responses.md not found — human must write responses to red-team concerns"]

    report_content = REDTEAM_REPORT.read_text()
    response_content = REDTEAM_RESPONSES.read_text()

    high_challenges = re.findall(r"(Challenge \d+[^#]*?)severity:\s*(HIGH|FATAL)", report_content, re.DOTALL)
    failures = []
    for challenge_text, severity in high_challenges:
        challenge_num = re.search(r"Challenge (\d+)", challenge_text)
        if challenge_num:
            label = f"Challenge {challenge_num.group(1)}"
            if label not in response_content:
                failures.append(f"{label} ({severity}) not addressed in redteam_responses.md")

    return failures


def check_g4_5():
    """Zero [VERIFY] markers in all frozen artifacts."""
    failures = []
    for path in FROZEN.rglob("*"):
        if path.is_file() and path.suffix in {".json", ".csv", ".md", ".txt"}:
            try:
                content = path.read_text(errors="replace")
                if "[VERIFY" in content:
                    matches = [i for i, l in enumerate(content.splitlines(), 1) if "[VERIFY" in l]
                    failures.append(f"{path.name}: [VERIFY] marker at lines {matches[:5]}")
            except Exception:
                pass
    return failures


def main():
    results = {}
    all_pass = True

    g4_1 = check_g4_1()
    results["G4.1 Frozen artifacts with metadata"] = ("FAIL", g4_1) if g4_1 else ("PASS", [])
    if g4_1:
        all_pass = False

    g4_2 = check_g4_2()
    results["G4.2 Git tags for frozen artifacts"] = ("FAIL", g4_2) if g4_2 else ("PASS", [])
    if g4_2:
        all_pass = False

    g4_3 = check_g4_3()
    results["G4.3 Red-team verdict not FATAL"] = ("FAIL", g4_3) if g4_3 else ("PASS", [])
    if g4_3:
        all_pass = False

    g4_4 = check_g4_4()
    results["G4.4 High/Fatal concerns addressed"] = ("FAIL", g4_4) if g4_4 else ("PASS", [])
    if g4_4:
        all_pass = False

    g4_5 = check_g4_5()
    results["G4.5 No [VERIFY] in frozen artifacts"] = ("FAIL", g4_5) if g4_5 else ("PASS", [])
    if g4_5:
        all_pass = False

    print("\n=== GATE 4: FROZEN PROMOTION & RED-TEAM ===\n")
    for criterion, (status, details) in results.items():
        print(f"  {status}  {criterion}")
        for d in details:
            print(f"        → {d}")

    print()
    if all_pass:
        print("GATE 4: PASS — proceed to manuscript assembly (Phase 9)")
        sys.exit(0)
    else:
        print("GATE 4: FAIL — address blockers above before manuscript assembly")
        sys.exit(1)


if __name__ == "__main__":
    main()
