"""
Fetcher: Eni World Energy Review 2025 (24th edition, October 2025) PDF.

The Eni WER provides global energy balance data by region, including oil
consumption, production, trade flows, and tanker demand. Used in Block D
for energy sector parameters.

Source: eni.com publications page
License: Publicly available; not for commercial redistribution.

Output: data/raw/D/eni_wer_2025.pdf  (raw PDF)

Run: python3 code/01_acquire/eni_wer.py
"""
import sys
from pathlib import Path

import requests

REPO = Path(__file__).resolve().parents[2]
RAW_D = REPO / "data" / "raw" / "D"
LOG = REPO / "data" / "raw" / "acquisition_log.md"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; academic research; contact aerostami@gmail.com)",
    "Accept": "application/pdf,*/*",
    "Referer": "https://www.eni.com/en-IT/media/publications/world-energy-review.html",
}
TIMEOUT = 120

# Try multiple known URL patterns for Eni WER 2024/2025 edition
URLS = [
    # 2025 edition (October 2025 release — 24th edition)
    "https://www.eni.com/assets/documents/eng/reports/2025/world-energy-review-2025.pdf",
    "https://www.eni.com/assets/documents/eng/just-transition/2025/world-energy-review-2025.pdf",
    # 2024 edition fallback (23rd edition) if 2025 not yet posted
    "https://www.eni.com/assets/documents/eng/reports/2024/world-energy-review-2024.pdf",
    "https://www.eni.com/assets/documents/eng/just-transition/2024/world-energy-review-2024.pdf",
]

RAW_D.mkdir(parents=True, exist_ok=True)

fetched = False
for url in URLS:
    year = "2025" if "2025" in url else "2024"
    out = RAW_D / f"eni_wer_{year}.pdf"
    print(f"Trying {url.split('/')[-1]} ...")
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT, stream=True)
        r.raise_for_status()
        # Verify it's actually a PDF
        content_type = r.headers.get("Content-Type", "")
        total = 0
        with open(out, "wb") as f:
            for chunk in r.iter_content(65536):
                f.write(chunk)
                total += len(chunk)
        if total < 50_000 or not out.read_bytes()[:4].startswith(b"%PDF"):
            out.unlink(missing_ok=True)
            print(f"  Not a valid PDF or too small ({total} bytes), skipping")
            continue
        print(f"  OK — {total:,} bytes PDF saved to {out.relative_to(REPO)}")
        fetched = True
        break
    except Exception as e:
        print(f"  FAILED: {e}")

if not fetched:
    with open(LOG, "a") as f:
        f.write(
            "\n| 2026-05-04 | eni_wer_2025 | "
            "eni.com/assets/documents/ (multiple PDF paths tried) | "
            "PDF not found at expected URL patterns | "
            "Manual download from https://www.eni.com/en-IT/media/publications/"
            "world-energy-review.html — save as data/raw/D/eni_wer_2025.pdf "
            "then run register_eni_wer.py |\n"
        )
    print("Eni WER PDF not found at automated URLs. Failure logged.")
    print("Manual download required from eni.com publications page.")
    sys.exit(1)

print("Run code/scripts/register_eni_wer.py next.")
