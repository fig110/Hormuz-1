"""
Validation: Eni World Energy Review 2025 PDF.

Checks: file exists, is a valid PDF (magic bytes %PDF-), file size ≥ 1 MB.

Manual download from eni.com required.
See docs/acquisition_failures.md for URL.
Save as data/raw/D/eni_wer_2025.pdf then run this script.

Run: python3 code/01_acquire/validate_eni_wer.py
Exit 0 = pass, exit 1 = fail.
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RAW_D = REPO / "data" / "raw" / "D"

candidates = ["eni_wer_2025.pdf", "eni_wer_2024.pdf"]
target = None
for fname in candidates:
    p = RAW_D / fname
    if p.exists():
        target = p
        break

if target is None:
    print("FAIL: No Eni WER PDF found in data/raw/D/")
    print("  Manual download from https://www.eni.com/en-IT/media/publications/world-energy-review.html")
    print("  Save as data/raw/D/eni_wer_2025.pdf")
    sys.exit(1)

size_mb = target.stat().st_size / 1e6
if size_mb < 1.0:
    print(f"FAIL: {target.name} is only {size_mb:.2f} MB — likely incomplete download")
    sys.exit(1)

with open(target, "rb") as f:
    magic = f.read(4)

if magic != b"%PDF":
    print(f"FAIL: {target.name} does not start with %PDF magic bytes — not a valid PDF")
    sys.exit(1)

print(f"PASS: {target.name} — {size_mb:.1f} MB, valid PDF")
