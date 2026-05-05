"""
Fetcher: Eurostat HICP All-items, monthly, 12 EU geos — extension through latest.

Per Session 4.6 / 4.8 PI brief: parent's master_block_b_hicp_panel.parquet ends
2025-12. The Hormuz event is 2026-02-28. Methods (b) and (c) need post-event
HICP observations. This script pulls the Eurostat HICP CP00 (All-items) annual-
rate (T_HICPMA_RT) directly from the public REST API for the same 12 geos as
the parent panel, then concatenates with the parent panel into a single
extended panel at data/processed/hicp_panel_extended.parquet.

Dataset code: prc_hicp_manr (HICP — Monthly Annual Rate of change), CP00.
Public Eurostat REST API; no API key.

Output:
  data/raw/B/hicp_panel_postevent.csv         (raw fetch)
  data/processed/hicp_panel_extended.parquet  (parent panel + post-event rows)

Run: python3 code/01_acquire/hicp_postevent.py
"""
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
sys.path.insert(0, str(REPO / "code" / "utils"))
from manifest_utils import sha256_file, upsert_manifest
import lineage as _lineage_mod

OUT_RAW = REPO / "data" / "raw" / "B" / "hicp_panel_postevent.csv"
OUT_PROCESSED = REPO / "data" / "processed" / "hicp_panel_extended.parquet"
PARENT_PANEL = REPO / ".." / ".." / "Data" / "processed" / "master_block_b_hicp_panel.parquet"
LOG = REPO / "data" / "raw" / "acquisition_log.md"

# Geos in the parent panel
GEOS = [
    "AT", "BE", "EU27_2020", "FI", "FR", "DE", "IE", "IT", "NL", "PL", "ES", "SE",
]
# Eurostat REST endpoint
API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hicp_manr"
MAX_ATTEMPTS = 3
BACKOFF = [5, 30, 120]


def fetch_eurostat() -> pd.DataFrame:
    params = [
        ("format", "JSON"),
        ("lang", "en"),
        ("coicop", "CP00"),
        ("sinceTimePeriod", "2025-12"),  # overlap with parent's last month
    ] + [("geo", g) for g in GEOS]
    last_err = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            r = requests.get(API, params=params, timeout=120)
            r.raise_for_status()
            return _eurostat_json_to_df(r.json())
        except Exception as exc:
            last_err = exc
            print(f"  attempt {attempt}: {type(exc).__name__}: {str(exc)[:120]}")
            if attempt < MAX_ATTEMPTS:
                time.sleep(BACKOFF[attempt - 1])
    raise RuntimeError(f"Eurostat fetch exhausted retries: {last_err}")


def _eurostat_json_to_df(data: dict) -> pd.DataFrame:
    """Eurostat JSON-stat to flat geo×month DataFrame."""
    dim = data["dimension"]
    geos_d = list(dim["geo"]["category"]["index"].keys())
    geo_index = dim["geo"]["category"]["index"]
    times_d = list(dim["time"]["category"]["index"].keys())
    time_index = dim["time"]["category"]["index"]
    coicops_d = list(dim["coicop"]["category"]["index"].keys())
    coicop_index = dim["coicop"]["category"]["index"]

    # Eurostat axis order: usually freq, unit, coicop, geo, time
    sizes = data["size"]
    id_order = data["id"]
    geo_axis = id_order.index("geo")
    time_axis = id_order.index("time")
    coicop_axis = id_order.index("coicop")

    values = data.get("value", {})
    rows = []
    # Walk all multi-index combinations
    from itertools import product
    axes_lengths = sizes
    for idx_tuple in product(*[range(l) for l in axes_lengths]):
        flat = 0
        stride = 1
        for ax, ax_idx in zip(reversed(idx_tuple), range(len(idx_tuple) - 1, -1, -1)):
            flat += ax * stride
            stride *= axes_lengths[ax_idx]
        # Recompute flat properly
        flat = 0
        for i, idx in enumerate(idx_tuple):
            stride = 1
            for j in range(i + 1, len(idx_tuple)):
                stride *= axes_lengths[j]
            flat += idx * stride
        v = values.get(str(flat))
        if v is None:
            continue
        geo_code = geos_d[idx_tuple[geo_axis]]
        time_code = times_d[idx_tuple[time_axis]]
        coicop_code = coicops_d[idx_tuple[coicop_axis]]
        if coicop_code != "CP00":
            continue
        rows.append({"geo": geo_code, "month": time_code, "hicp_yoy": v})
    return pd.DataFrame(rows)


def main():
    print("Fetching post-event HICP CP00 from Eurostat …")
    OUT_RAW.parent.mkdir(parents=True, exist_ok=True)
    OUT_PROCESSED.parent.mkdir(parents=True, exist_ok=True)

    df_new = fetch_eurostat()
    if df_new.empty:
        print("ERROR: empty response from Eurostat")
        sys.exit(1)
    df_new["month_utc"] = pd.PeriodIndex(df_new["month"], freq="M").to_timestamp() + pd.offsets.MonthEnd(0)
    df_new = df_new[["geo", "month_utc", "hicp_yoy"]].sort_values(["geo", "month_utc"])

    # Map Eurostat ISO codes to parent's geo-name strings
    name_map = {
        "AT": "Austria", "BE": "Belgium", "EU27_2020": "European Union - 27 countries (from 2020)",
        "FI": "Finland", "FR": "France", "DE": "Germany",
        "IE": "Ireland", "IT": "Italy", "NL": "Netherlands",
        "PL": "Poland", "ES": "Spain", "SE": "Sweden",
    }
    df_new["geo"] = df_new["geo"].map(name_map)
    df_new["coicop"] = "All-items HICP"

    df_new.to_csv(OUT_RAW, index=False)
    print(f"  wrote {len(df_new)} new rows → {OUT_RAW.relative_to(REPO)}")

    # Concatenate with parent panel
    parent = pd.read_parquet(PARENT_PANEL)
    parent["month_utc"] = pd.to_datetime(parent["month_utc"]) + pd.offsets.MonthEnd(0)
    # Filter parent to All-items HICP
    parent = parent[parent["coicop"] == "All-items HICP"].copy()
    # Filter parent up to 2025-12 (avoid double-counting overlap)
    parent_pre = parent[parent["month_utc"] <= pd.Timestamp("2025-12-31")]
    # New rows: only post-2025-12 (Eurostat may include 2025-12 in our overlap)
    new_post = df_new[df_new["month_utc"] > pd.Timestamp("2025-12-31")]
    extended = pd.concat([parent_pre, new_post], ignore_index=True).sort_values(["geo", "month_utc"])

    extended.to_parquet(OUT_PROCESSED, index=False)
    print(f"  wrote {len(extended)} extended rows → {OUT_PROCESSED.relative_to(REPO)}")

    # Manifest registration for the raw fetch
    h = sha256_file(OUT_RAW)
    fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    upsert_manifest({
        "dataset_id": "eurostat_hicp_postevent_panel",
        "path": str(OUT_RAW.relative_to(REPO)),
        "source_url": (
            "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/"
            "data/prc_hicp_manr?coicop=CP00&geo=...&sinceTimePeriod=2025-12"
        ),
        "fetch_date": fetch_date,
        "sha256": h,
        "intended_use": (
            "Post-event HICP CP00 monthly annual rate for 12 EU geos "
            "(2026-01 → latest); concatenated with parent's "
            "master_block_b_hicp_panel.parquet to produce "
            "data/processed/hicp_panel_extended.parquet for Methods (b) and (c)."
        ),
        "license_note": "Eurostat open data, free reuse with attribution",
        "parent_repo_equivalent_id_if_any": None,
    })

    # Lineage sidecar for the extended parquet
    inputs = [
        {"source": "parent_dataset_id:eurostat_hicp_prc_hicp_manr",
         "sha256": "see_parent_manifest_for_authoritative_hash",
         "role": "pre-2026 HICP panel rows (filtered to All-items HICP)"},
        {"source": "this_repo_dataset_id:eurostat_hicp_postevent_panel",
         "sha256": h,
         "role": "post-event HICP rows 2026-01 → latest"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT_PROCESSED,
        artifact_id="hicp_panel_extended",
        inputs=inputs,
        produced_by="code/01_acquire/hicp_postevent.py",
        pap_version="exploratory",
        seed=20260501,
    )
    _lineage_mod.update_consumed_by(
        "eurostat_hicp_prc_hicp_manr", "hicp_panel_extended", scope="parent"
    )
    _lineage_mod.update_consumed_by(
        "eurostat_hicp_postevent_panel", "hicp_panel_extended", scope="this_repo"
    )

    # Per-geo coverage summary
    print("\nPost-event coverage per geo:")
    new_post_by_geo = new_post.groupby("geo")["month_utc"].agg(["min", "max", "count"])
    if len(new_post_by_geo) == 0:
        print("  EMPTY — Eurostat has not published any HICP data after 2025-12")
        print("  (API metadata: OBS_PERIOD_OVERALL_LATEST=2025-12; last update 2026-02-06)")
        print("  → Methods (b) and (c) on HICP cannot identify post-event response yet.")
        print("  Re-run this script after Eurostat publishes 2026 HICP data.")
    else:
        print(new_post_by_geo.to_string())
    print(f"\nDONE. Extended panel: {len(extended)} rows × 12 geos × {extended['month_utc'].nunique()} months")


if __name__ == "__main__":
    main()
