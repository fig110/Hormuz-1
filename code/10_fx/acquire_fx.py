"""
Acquire six daily USD exchange-rate series from FRED (flagship FX module).

Self-contained acquisition for the within-FX placebo and the R&R-inventory
six-currency cross-section. Stores the RAW FRED series faithfully (native
quoting convention, no transformation at acquisition); the USD-appreciation
normalization is applied and documented downstream in compute_fx_placebo.py.

Writes its own parquet + lineage + manifest under data/raw/fx/. Does NOT
modify code/01_acquire/commodities/_helpers.py.

TRANSPORT NOTE. fred.stlouisfed.org is intermittently unreachable from
this environment (~50% read-timeout rate, hitting both python-requests
and curl alike — a network-position issue, not a series or transport
problem; individual series return clean 630-row CSVs when a request
lands in a good window). We therefore fetch via a curl subprocess with
persistent per-series retries (many attempts, fixed spacing) so each
series is caught in a good window. The acquired CSV is validated
(HTTP 200, two columns, >100 rows) before it is accepted.

FRED quoting conventions (CRITICAL — differ across pairs):
  USD-per-foreign (a rise = USD WEAKENING): DEXUSEU, DEXUSUK, DEXUSAL
  foreign-per-USD (a rise = USD STRENGTHENING): DEXJPUS, DEXSZUS, DEXCAUS
The `usd_is_numerator` flag below records, per series, whether the stored
raw value is already "USD strength" (foreign-per-USD, flag False meaning
USD is the denominator currency... see compute step) — the convention is
resolved explicitly in compute_fx_placebo.py, not here.

Output: data/raw/fx/<dataset_id>.parquet + .lineage.yaml; manifest entries.

Run: python3 code/10_fx/acquire_fx.py
"""
from __future__ import annotations

import io
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "code" / "scripts"))
sys.path.insert(0, str(REPO / "code" / "utils"))

from manifest_utils import sha256_file, upsert_manifest  # noqa: E402
import lineage as _lineage_mod  # noqa: E402


class AcquireError(RuntimeError):
    """Raised when a series cannot be acquired within the contract."""


RAW_FX = REPO / "data" / "raw" / "fx"
RAW_FX.mkdir(parents=True, exist_ok=True)

CURL_ATTEMPTS = 10
CURL_SPACING_S = 8
CURL_MAX_TIME_S = 45


def fetch_fred_via_curl(series_id: str) -> pd.DataFrame:
    """Fetch a daily FRED series via curl (proven-reachable transport here).

    Persistent retries to ride through the endpoint's intermittency.
    Returns ['date','value'] sorted, NaN-dropped. Raises AcquireError on
    persistent failure.
    """
    url = (f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
           f"&cosd=2024-01-01")
    last = ""
    for attempt in range(1, CURL_ATTEMPTS + 1):
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tf:
            tmp = Path(tf.name)
        try:
            proc = subprocess.run(
                ["curl", "-s", "--max-time", str(CURL_MAX_TIME_S),
                 "-o", str(tmp), "-w", "%{http_code}", url],
                capture_output=True, text=True,
            )
            code = (proc.stdout or "").strip()
            if code == "200" and tmp.exists() and tmp.stat().st_size > 200:
                df = pd.read_csv(io.BytesIO(tmp.read_bytes()))
                if len(df.columns) == 2:
                    df.columns = ["date", "value"]
                    df["date"] = pd.to_datetime(df["date"]).dt.date
                    df["value"] = pd.to_numeric(df["value"], errors="coerce")
                    df = df.dropna(subset=["value"]).sort_values("date").reset_index(drop=True)
                    if len(df) > 100:
                        print(f"    attempt {attempt}: OK ({len(df)} rows)")
                        return df
                    last = f"only {len(df)} rows"
                else:
                    last = f"unexpected columns {list(df.columns)}"
            else:
                last = f"HTTP={code or '000'}"
        except Exception as e:  # noqa: BLE001
            last = str(e)
        finally:
            tmp.unlink(missing_ok=True)
        print(f"    attempt {attempt}/{CURL_ATTEMPTS} failed: {last}")
        if attempt < CURL_ATTEMPTS:
            time.sleep(CURL_SPACING_S)
    raise AcquireError(f"FRED {series_id}: {CURL_ATTEMPTS} curl attempts failed; last={last}")

# (series_id, dataset_id, fred_quote_description, foreign_per_usd?)
#   foreign_per_usd = True  -> raw value is units of foreign currency per 1 USD
#                              (a rise = USD appreciation); USD-strength = value
#   foreign_per_usd = False -> raw value is USD per 1 foreign currency
#                              (a rise = USD depreciation); USD-strength = 1/value
SERIES = [
    ("DEXUSEU", "fx_usd_eur_fred", "U.S. Dollars per Euro",            False),
    ("DEXUSUK", "fx_usd_gbp_fred", "U.S. Dollars per UK Pound",        False),
    ("DEXJPUS", "fx_jpy_usd_fred", "Japanese Yen per U.S. Dollar",     True),
    ("DEXSZUS", "fx_chf_usd_fred", "Swiss Francs per U.S. Dollar",     True),
    ("DEXUSAL", "fx_usd_aud_fred", "U.S. Dollars per Australian Dollar", False),
    ("DEXCAUS", "fx_cad_usd_fred", "Canadian Dollars per U.S. Dollar", True),
]

EVENT_WINDOW_START = "2026-02-01"
EVENT_WINDOW_END = "2026-05-04"


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def event_window_coverage(df, freq="daily"):
    d = pd.to_datetime(df["date"])
    sub = df[(d >= pd.Timestamp(EVENT_WINDOW_START)) & (d <= pd.Timestamp(EVENT_WINDOW_END))]
    expected = len(pd.bdate_range(EVENT_WINDOW_START, EVENT_WINDOW_END))
    return len(sub), expected


def main() -> int:
    failures = []
    for series_id, dataset_id, desc, foreign_per_usd in SERIES:
        print(f"\nFetching FRED {series_id} ({desc})...")
        try:
            df = fetch_fred_via_curl(series_id)
        except AcquireError as e:
            print(f"  FAILED: {e}")
            failures.append((series_id, str(e)))
            continue
        out = RAW_FX / f"{dataset_id}.parquet"
        df.to_parquet(out, index=False)
        role = (f"Raw FRED {series_id}: {desc}. "
                f"foreign_per_usd={foreign_per_usd} "
                f"(True: raw value IS USD strength; False: USD strength = 1/value). "
                f"Normalization to USD-appreciation log return applied in "
                f"compute_fx_placebo.py, not at acquisition.")
        _lineage_mod.write_lineage_header(
            artifact_path=out,
            artifact_id=dataset_id,
            inputs=[{"source": f"fred:{series_id}",
                     "sha256": "n/a (live FRED endpoint)",
                     "role": role}],
            produced_by="code/10_fx/acquire_fx.py",
            pap_version="exploratory",
            seed=None,
        )
        h = sha256_file(out)
        upsert_manifest({
            "dataset_id": dataset_id,
            "path": str(out.relative_to(REPO)),
            "source_url": f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}",
            "fetch_date": _now(),
            "sha256": h,
            "intended_use": (f"Daily {desc} (FRED {series_id}). Within-FX placebo "
                             f"(CAD/JPY/EUR) and R&R-inventory six-currency "
                             f"cross-section. Raw native convention; normalized "
                             f"downstream."),
            "license_note": "U.S. government data, public domain (FRB H.10 via FRED).",
            "parent_repo_equivalent_id_if_any": None,
        })
        n_ev, exp_ev = event_window_coverage(df)
        first, last = df["date"].iloc[0], df["date"].iloc[-1]
        print(f"  rows={len(df)} ({first} -> {last}); event-window {n_ev}/{exp_ev}; sha256={h[:16]}...")

    if failures:
        print("\n*** SURFACE-AND-STOP: FRED acquisition failures ***")
        for sid, err in failures:
            print(f"    {sid}: {err}")
        return 1
    print("\nAll six FX series acquired.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
