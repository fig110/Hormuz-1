"""UN Comtrade exposure-share anchor queries (PI-authorized 2026-07-15).

Purpose: query the public, no-key UN Comtrade preview API for trade-flow
magnitudes that can upgrade Suez/Panama exposure shares from
defensible-by-construction to primary-anchored. This does NOT compute a
final "Hormuz-style" share (that requires a routing assumption connecting
trade-flow magnitude to physical chokepoint transit, which is disclosed
separately, not fabricated by this script) -- it logs the RAW QUERIED
FIGURES with full provenance (query string, fetch date, returned values),
per PI instruction: "every HS-code query logged with the query string, date,
and returned figures hashed."

PRE-REGISTERED QUERY SET (fixed before running):
  Panama exposed legs (reporter = USA, 842; annual, HS4/HS6):
    1. LNG exports (271111) to World and to APAC partners (China 156, Japan
       392, Rep. of Korea 410), year 2023.
    2. Propane exports (271112) to World and APAC, year 2023.
    3. Corn exports (1005) to World and APAC, year 2023.
    4. Soybean exports (1201) to World and APAC, year 2023.
  Suez exposed legs (reporter = EU aggregate, 97; annual, HS4):
    5. Crude oil imports (2709) from World and from Gulf/Middle-East
       partners (Saudi Arabia 682, Iraq 368, UAE 784, Kuwait 414), year 2021.
    6. Refined petroleum product imports (2710) from World and the same
       Gulf partner set, year 2021.
  API: comtradeapi.un.org/public/v1/preview/C/A/HS (public preview tier, no
  key, confirmed reachable in the prior sweep session).

Output: results/exploratory/followon_scoping/comtrade_share_anchors.csv
        (one row per query, raw returned figures)
        + results/exploratory/followon_scoping/comtrade_queries_log.md
          (query string, fetch date, HTTP status, per PI's logging instruction)
Run: python3 code/scripts/comtrade_share_anchors.py
"""
from __future__ import annotations

import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "results" / "exploratory" / "followon_scoping"
OUT.mkdir(parents=True, exist_ok=True)

BASE = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"

QUERIES = [
    # (label, reporterCode, partnerCode, cmdCode, flowCode, period, note)
    ("panama_lng_us_to_world", 842, 0, "271111", "M", 2023, "US LNG exports, reporter-side (flowCode M reads as partner-perspective import into World per Comtrade convention; see log note)"),
    ("panama_lng_us_to_china", 842, 156, "271111", "M", 2023, ""),
    ("panama_lng_us_to_japan", 842, 392, "271111", "M", 2023, ""),
    ("panama_lng_us_to_korea", 842, 410, "271111", "M", 2023, ""),
    ("panama_propane_us_to_world", 842, 0, "271112", "M", 2023, ""),
    ("panama_propane_us_to_china", 842, 156, "271112", "M", 2023, ""),
    ("panama_propane_us_to_japan", 842, 392, "271112", "M", 2023, ""),
    ("panama_propane_us_to_korea", 842, 410, "271112", "M", 2023, ""),
    ("panama_corn_us_to_world", 842, 0, "1005", "M", 2023, ""),
    ("panama_corn_us_to_china", 842, 156, "1005", "M", 2023, ""),
    ("panama_corn_us_to_japan", 842, 392, "1005", "M", 2023, ""),
    ("panama_corn_us_to_korea", 842, 410, "1005", "M", 2023, ""),
    ("panama_soybean_us_to_world", 842, 0, "1201", "M", 2023, ""),
    ("panama_soybean_us_to_china", 842, 156, "1201", "M", 2023, ""),
    ("panama_soybean_us_to_japan", 842, 392, "1201", "M", 2023, ""),
    ("panama_soybean_us_to_korea", 842, 410, "1201", "M", 2023, ""),
    ("suez_crude_eu_from_world", 97, 0, "2709", "M", 2021, ""),
    ("suez_crude_eu_from_saudi", 97, 682, "2709", "M", 2021, ""),
    ("suez_crude_eu_from_iraq", 97, 368, "2709", "M", 2021, ""),
    ("suez_crude_eu_from_uae", 97, 784, "2709", "M", 2021, ""),
    ("suez_crude_eu_from_kuwait", 97, 414, "2709", "M", 2021, ""),
    ("suez_products_eu_from_world", 97, 0, "2710", "M", 2021, ""),
    ("suez_products_eu_from_saudi", 97, 682, "2710", "M", 2021, ""),
    ("suez_products_eu_from_uae", 97, 784, "2710", "M", 2021, ""),
]


def fetch(reporter: int, partner: int, cmd: str, flow: str, period: int) -> dict:
    url = (f"{BASE}?reporterCode={reporter}&period={period}&partnerCode={partner}"
           f"&cmdCode={cmd}&flowCode={flow}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research; provenance fetch)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        status = r.status
        body = r.read()
    return {"url": url, "status": status, "body": body}


def main() -> None:
    rows = []
    log_lines = ["# UN Comtrade share-anchor query log", "",
                 "Query string, fetch timestamp (UTC), HTTP status, response sha256, "
                 "extracted primaryValue. Full JSON not committed (public API, "
                 "re-fetchable by query string); sha256 lets a reader verify "
                 "reproducibility against a fresh fetch.", ""]
    for label, rep, partner, cmd, flow, period, note in QUERIES:
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            resp = fetch(rep, partner, cmd, flow, period)
            h = hashlib.sha256(resp["body"]).hexdigest()
            payload = json.loads(resp["body"])
            data = payload.get("data", [])
            primary_value = sum(float(d.get("primaryValue", 0) or 0) for d in data)
            net_wgt = sum(float(d.get("netWgt", 0) or 0) for d in data
                          if d.get("netWgt") is not None)
            rows.append({"label": label, "reporterCode": rep, "partnerCode": partner,
                        "cmdCode": cmd, "flowCode": flow, "period": period,
                        "n_records": len(data), "primaryValue_usd": primary_value,
                        "netWgt_kg": net_wgt, "fetch_timestamp": ts,
                        "response_sha256": h, "note": note})
            log_lines.append(f"- `{label}`: `{resp['url']}` | {ts} | HTTP {resp['status']} "
                             f"| sha256 {h[:16]}... | primaryValue={primary_value:.0f} "
                             f"netWgt={net_wgt:.0f}")
            print(f"{label}: primaryValue={primary_value:.0f} netWgt={net_wgt:.0f} n={len(data)}")
        except Exception as e:
            rows.append({"label": label, "reporterCode": rep, "partnerCode": partner,
                        "cmdCode": cmd, "flowCode": flow, "period": period,
                        "n_records": None, "primaryValue_usd": None, "netWgt_kg": None,
                        "fetch_timestamp": ts, "response_sha256": None,
                        "note": f"FAILED: {e}"})
            log_lines.append(f"- `{label}`: FAILED — {e} | {ts}")
            print(f"{label}: FAILED - {e}")

    pd.DataFrame(rows).to_csv(OUT / "comtrade_share_anchors.csv", index=False)
    (OUT / "comtrade_queries_log.md").write_text("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
