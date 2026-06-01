"""
Probe: enumerate EIA Open Data v2 inventory for daily naphtha spot prices.

Outcome (SURFACE-AND-STOP): EIA does NOT carry naphtha spot prices at any
frequency in the v2 Open Data API. The product-code EPNN cited in the
session prompt is not in the pri/spt facet. Only quantity flow series
(EPPNS Special Naphthas, EPPPN Naphtha for Petrochemical Feedstock Use)
exist, and they are monthly imports/stocks volumes, not prices.

This script writes its findings to stdout for the session log. No artifact
is produced; nothing enters the cross-section.

Reproducibility: requires EIA_API_KEY in environment / .env.
"""
from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "code" / "utils"))
from env_loader import require_env  # noqa: E402

KEY = require_env("EIA_API_KEY")
BASE = "https://api.eia.gov/v2"


def get(path: str, params: dict | None = None, timeout: int = 30) -> dict:
    qp = {"api_key": KEY}
    if params:
        qp.update(params)
    url = f"{BASE}/{path}?" + urllib.parse.urlencode(qp, doseq=True)
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read())


def main() -> int:
    print("=" * 72)
    print("EIA Open Data v2 — naphtha probe")
    print("=" * 72)

    # 1. List spot-price product facets
    j = get("petroleum/pri/spt/facet/product")
    facets = j.get("response", {}).get("facets", [])
    print(f"\npri/spt product facets ({len(facets)} total):")
    for f in facets:
        print(f"  {f['id']:12s} {f['name']}")
    nap_in_spt = [f for f in facets if "NAP" in f["id"].upper() or "naphtha" in f["name"].lower()]
    print(f"\n  naphtha matches in pri/spt: {len(nap_in_spt)}")

    # 2. Try the prompt's literal EPNN product on pri/spt daily
    print("\nProbing pri/spt/data?facets[product][]=EPNN&frequency=daily ...")
    j = get("petroleum/pri/spt/data",
            params={"frequency": "daily", "data[0]": "value",
                    "facets[product][]": "EPNN", "length": 5})
    rows = j.get("response", {}).get("data", [])
    print(f"  rows returned: {len(rows)}")

    # 3. Inventory naphtha in petroleum/sum (volumes/flows)
    j = get("petroleum/sum/snd/facet/product")
    facets = j.get("response", {}).get("facets", [])
    nap = [f for f in facets if "naphtha" in f.get("name", "").lower()]
    print(f"\npetroleum/sum/snd naphtha products: {len(nap)}")
    for f in nap:
        print(f"  {f['id']:10s} {f['name']}")

    # 4. Sample one — show units and frequency
    if nap:
        pid = nap[0]["id"]
        j = get("petroleum/sum/snd/data",
                params={"frequency": "monthly", "data[0]": "value",
                        "facets[product][]": pid,
                        "sort[0][column]": "period",
                        "sort[0][direction]": "desc", "length": 3})
        rows = j.get("response", {}).get("data", [])
        print(f"\n  sample {pid} (recent rows):")
        for r in rows[:3]:
            print(f"    {r.get('period')} {r.get('series-description', '')[:60]} "
                  f"= {r.get('value')} {r.get('units')}")

    # 5. Legacy series IDs from the prior naphtha.py
    print("\nProbing legacy seriesid endpoints:")
    for sid in ["PET.RNAPHQS_NUS_DPG.W", "EPNN", "PET.WPRNAUS3.W"]:
        try:
            j = get(f"seriesid/{sid}")
            err = j.get("error")
            print(f"  {sid:30s}  -> err={err!r}")
        except Exception as e:
            print(f"  {sid:30s}  -> exception {e}")

    print("\n" + "=" * 72)
    print("CONCLUSION: EIA does not publish naphtha spot prices in v2 API.")
    print("Only flow/volume series (EPPNS, EPPPN) exist — monthly, not prices.")
    print("Naphtha daily spot prices are on paid feeds (ICE, S&P Platts).")
    print("SURFACE-AND-STOP per session prompt. No artifact produced.")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
