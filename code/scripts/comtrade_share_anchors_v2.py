"""UN Comtrade share-anchor re-query, v2 (PI-authorized paced re-query, 2026-07-15).

Fixes the v1 flow-code bug (`comtrade_share_anchors.py`, commit a3630d8): reporter
=USA, partner=Japan/China/Korea queries used flowCode="M" (US IMPORTS from that
partner), which is the wrong direction for "US EXPORTS to Asia via Panama."
Diagnosed 2026-07-15 by a single confirmatory query (flowCode="X" for
USA->Japan LNG 2023 returned real nonzero data: $2.096B, matching plausible
US LNG export volumes), confirming the v1 zeros were a flow-code artifact, not
missing trade. Suez's EU-reporter queries used "M" correctly (EU imports FROM
Gulf states) and are NOT re-run here -- v1's Suez figures stand as before,
still not treated as final anchors without cross-check.

Discipline (PI): "respect the 429s (rate-limit backoff, don't hammer)." This
version sleeps between requests and retries once on 429 with a longer delay,
rather than firing 24 requests back-to-back as v1 did.

PRE-REGISTERED QUERY SET (Panama legs only, corrected direction):
  reporter=USA(842), flowCode=X (exports), partner in {World(0), China(156),
  Japan(392), Rep. of Korea(410)}, commodities {LNG 271111, Propane 271112,
  Corn 1005, Soybean 1201}, year 2023.

Output: results/exploratory/followon_scoping/comtrade_share_anchors_v2.csv
        results/exploratory/followon_scoping/comtrade_queries_log_v2.md
Run: python3 code/scripts/comtrade_share_anchors_v2.py
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "results" / "exploratory" / "followon_scoping"
BASE = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"

SLEEP_BETWEEN = 3.0
RETRY_SLEEP = 20.0

QUERIES = [
    ("panama_lng_us_export_world", 842, 0, "271111"),
    ("panama_lng_us_export_china", 842, 156, "271111"),
    ("panama_lng_us_export_japan", 842, 392, "271111"),
    ("panama_lng_us_export_korea", 842, 410, "271111"),
    ("panama_propane_us_export_world", 842, 0, "271112"),
    ("panama_propane_us_export_china", 842, 156, "271112"),
    ("panama_propane_us_export_japan", 842, 392, "271112"),
    ("panama_propane_us_export_korea", 842, 410, "271112"),
    ("panama_corn_us_export_world", 842, 0, "1005"),
    ("panama_corn_us_export_china", 842, 156, "1005"),
    ("panama_corn_us_export_japan", 842, 392, "1005"),
    ("panama_corn_us_export_korea", 842, 410, "1005"),
    ("panama_soybean_us_export_world", 842, 0, "1201"),
    ("panama_soybean_us_export_china", 842, 156, "1201"),
    ("panama_soybean_us_export_japan", 842, 392, "1201"),
    ("panama_soybean_us_export_korea", 842, 410, "1201"),
]


def fetch(reporter: int, partner: int, cmd: str) -> dict:
    url = f"{BASE}?reporterCode={reporter}&period=2023&partnerCode={partner}&cmdCode={cmd}&flowCode=X"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research; provenance fetch)"})
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return {"url": url, "status": r.status, "body": r.read()}
        except Exception as e:
            if attempt == 1 and "429" in str(e):
                time.sleep(RETRY_SLEEP)
                continue
            raise
    raise RuntimeError("unreachable")


def main() -> None:
    rows, log_lines = [], ["# UN Comtrade share-anchor query log v2 (flow-code corrected)", ""]
    for label, rep, partner, cmd in QUERIES:
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            resp = fetch(rep, partner, cmd)
            h = hashlib.sha256(resp["body"]).hexdigest()
            payload = json.loads(resp["body"])
            data = payload.get("data", [])
            pv = sum(float(d.get("primaryValue", 0) or 0) for d in data)
            wgt = sum(float(d.get("netWgt", 0) or 0) for d in data if d.get("netWgt") is not None)
            rows.append({"label": label, "reporterCode": rep, "partnerCode": partner,
                        "cmdCode": cmd, "flowCode": "X", "period": 2023,
                        "n_records": len(data), "primaryValue_usd": pv, "netWgt_kg": wgt,
                        "fetch_timestamp": ts, "response_sha256": h})
            log_lines.append(f"- `{label}`: `{resp['url']}` | {ts} | HTTP {resp['status']} "
                             f"| sha256 {h[:16]}... | primaryValue={pv:.0f} netWgt={wgt:.0f} n={len(data)}")
            print(f"{label}: primaryValue={pv:.0f} netWgt={wgt:.0f} n={len(data)}")
        except Exception as e:
            rows.append({"label": label, "reporterCode": rep, "partnerCode": partner,
                        "cmdCode": cmd, "flowCode": "X", "period": 2023,
                        "n_records": None, "primaryValue_usd": None, "netWgt_kg": None,
                        "fetch_timestamp": ts, "response_sha256": None})
            log_lines.append(f"- `{label}`: FAILED — {e} | {ts}")
            print(f"{label}: FAILED - {e}")
        time.sleep(SLEEP_BETWEEN)

    pd.DataFrame(rows).to_csv(OUT / "comtrade_share_anchors_v2.csv", index=False)
    (OUT / "comtrade_queries_log_v2.md").write_text("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
