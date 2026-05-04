"""Check all non-PENDING manifest entries against sha256 on disk."""
import yaml, hashlib, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
manifest = yaml.safe_load((REPO / "data/raw/manifest.yaml").read_text())
failures, skipped, verified = [], [], []
for entry in manifest.get("files", []):
    h = entry.get("sha256", "PENDING")
    p = REPO / entry.get("path", "")
    if h in ("PENDING", None, ""):
        skipped.append(entry.get("path", "?"))
        continue
    if not p.exists():
        failures.append(f"FILE MISSING: {entry.get('path', '?')}")
        continue
    actual = hashlib.sha256(p.read_bytes()).hexdigest()
    if actual != h:
        failures.append(f"MISMATCH: {p.relative_to(REPO)}")
    else:
        verified.append(entry.get("path", "?"))
if failures:
    for f in failures:
        print(f"FAIL: {f}")
    sys.exit(1)
print(f"PASS: {len(verified)} verified, {len(skipped)} PENDING skipped")
