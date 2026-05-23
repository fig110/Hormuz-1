"""
Shared helpers for Phase 1 commodity acquisition scripts.

Each commodity fetcher in this directory:
  1. Calls one of the fetch_* helpers below to retrieve a daily price series.
  2. Writes a parquet file under data/raw/commodities/<name>_daily.parquet.
  3. Calls write_sidecar() to drop a .lineage.yaml next to the parquet.
  4. Calls register_in_manifest() so manifest.yaml gets the entry + sha256.
  5. Prints a one-line acquisition summary including event-window coverage.

Surface-and-stop convention: on any failure that prevents writing a clean
daily series over the event window (2026-02-01 → 2026-05-04), the helper
raises a structured `AcquireError` and the caller exits non-zero. Helpers
never silently substitute tickers or interpolate frequency.

Time budget: each helper has a 30s per-attempt cap and a 3-attempt cap with
linear backoff. Slow networks are surfaced as failures, not retried forever.
"""
from __future__ import annotations

import io
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
import yaml

REPO = Path(__file__).resolve().parents[3]
RAW_DIR = REPO / "data" / "raw" / "commodities"
MANIFEST = REPO / "data" / "raw" / "manifest.yaml"
LOG = REPO / "data" / "raw" / "acquisition_log.md"
sys.path.insert(0, str(REPO / "code" / "scripts"))
sys.path.insert(0, str(REPO / "code" / "utils"))
from manifest_utils import sha256_file, upsert_manifest  # noqa: E402
import lineage as _lineage_mod  # noqa: E402

UA = "Mozilla/5.0 (academic research; contact aerostami@gmail.com)"
TIMEOUT = 30
MAX_ATTEMPTS = 3
BACKOFF = [5, 15, 30]

EVENT_WINDOW_START = "2026-02-01"
EVENT_WINDOW_END = "2026-05-04"


class AcquireError(RuntimeError):
    """Raised when an acquisition fails the contract."""


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ─────────────────────── FRED ───────────────────────

def fetch_fred_series(series_id: str) -> pd.DataFrame:
    """Fetch a daily FRED series via fredgraph CSV (no API key).

    Returns DataFrame with columns ['date', 'value'] sorted by date,
    NaN values dropped. Raises AcquireError on persistent failure.
    """
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
    last_err = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=TIMEOUT)
            r.raise_for_status()
            df = pd.read_csv(io.BytesIO(r.content))
            cols = list(df.columns)
            if len(cols) != 2:
                raise AcquireError(f"FRED {series_id}: unexpected columns {cols}")
            df.columns = ["date", "value"]
            df["date"] = pd.to_datetime(df["date"]).dt.date
            # FRED uses "." for missing — coerce
            df["value"] = pd.to_numeric(df["value"], errors="coerce")
            df = df.dropna(subset=["value"]).sort_values("date").reset_index(drop=True)
            return df
        except Exception as e:
            last_err = e
            print(f"  attempt {attempt}/{MAX_ATTEMPTS} failed: {e}")
            if attempt < MAX_ATTEMPTS:
                time.sleep(BACKOFF[attempt - 1])
    raise AcquireError(f"FRED {series_id}: all {MAX_ATTEMPTS} attempts failed; last={last_err}")


# ─────────────────────── Yahoo Finance ───────────────────────

def fetch_yfinance_daily(ticker: str, start: str = "2024-01-01") -> pd.DataFrame:
    """Fetch daily closes via yfinance. Returns ['date', 'value'].

    Surface-and-stop on empty/none; no silent ticker substitution.
    """
    try:
        import yfinance as yf
    except ImportError as e:
        raise AcquireError(f"yfinance import failed: {e}")
    last_err = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            df = yf.download(ticker, interval="1d", start=start,
                             auto_adjust=False, progress=False, threads=False)
            if df is None or df.empty:
                raise AcquireError(f"{ticker}: empty DataFrame")
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            if "Close" not in df.columns:
                raise AcquireError(f"{ticker}: no Close column; got {list(df.columns)}")
            out = df[["Close"]].copy()
            out.columns = ["value"]
            out.index = pd.to_datetime(out.index).date
            out.index.name = "date"
            out = out.reset_index().dropna(subset=["value"])
            out = out.sort_values("date").reset_index(drop=True)
            return out
        except Exception as e:
            last_err = e
            print(f"  attempt {attempt}/{MAX_ATTEMPTS} {ticker} failed: {e}")
            if attempt < MAX_ATTEMPTS:
                time.sleep(BACKOFF[attempt - 1])
    raise AcquireError(f"yfinance {ticker}: all {MAX_ATTEMPTS} attempts failed; last={last_err}")


# ─────────────────────── Stooq (free fallback for some futures) ───────────────────────

def fetch_stooq_daily(symbol: str) -> pd.DataFrame:
    """Fetch daily OHLC from stooq.com free CSV. Returns ['date','value'].

    Stooq hosts free OHLC for many futures symbols (e.g., wheat 'zw.f', iron-ore
    'fef.l'). Used as a backup when yfinance returns empty.
    """
    url = f"https://stooq.com/q/d/l/?s={symbol}&i=d"
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=TIMEOUT)
            r.raise_for_status()
            if len(r.content) < 200:
                raise AcquireError(f"stooq {symbol}: response too small ({len(r.content)} bytes)")
            df = pd.read_csv(io.BytesIO(r.content))
            if "Date" not in df.columns or "Close" not in df.columns:
                raise AcquireError(f"stooq {symbol}: unexpected columns {list(df.columns)}")
            out = df[["Date", "Close"]].copy()
            out.columns = ["date", "value"]
            out["date"] = pd.to_datetime(out["date"]).dt.date
            out["value"] = pd.to_numeric(out["value"], errors="coerce")
            out = out.dropna(subset=["value"]).sort_values("date").reset_index(drop=True)
            return out
        except Exception as e:
            print(f"  stooq attempt {attempt}/{MAX_ATTEMPTS} {symbol}: {e}")
            if attempt < MAX_ATTEMPTS:
                time.sleep(BACKOFF[attempt - 1])
    raise AcquireError(f"stooq {symbol}: all attempts failed")


# ─────────────────────── EIA spot prices (weekly naphtha) ───────────────────────

def fetch_eia_weekly_series(series_id: str) -> pd.DataFrame:
    """Fetch EIA petroleum weekly series via EIA Open Data v2 endpoint (no key required for some).

    Series IDs follow EIA naming, e.g.:
      'PET.RNAPHQS_NUS_DPG.W' (US Gulf Coast Naphtha weekly spot, dollars/gal)

    Returns ['date', 'value']. NB: weekly frequency; do not interpolate
    upstream of cross-sectional alignment.
    """
    # EIA v2 open API. Public endpoint.
    url = (f"https://api.eia.gov/v2/petroleum/pri/spt/data/?frequency=weekly"
           f"&data[0]=value&facets[series][]={series_id}&sort[0][column]=period"
           f"&sort[0][direction]=asc&offset=0&length=5000")
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=TIMEOUT)
            r.raise_for_status()
            payload = r.json()
            rows = (payload.get("response") or {}).get("data") or []
            if not rows:
                raise AcquireError(f"EIA {series_id}: empty payload")
            df = pd.DataFrame(rows)
            if "period" not in df.columns or "value" not in df.columns:
                raise AcquireError(f"EIA {series_id}: missing period/value")
            out = df[["period", "value"]].copy()
            out.columns = ["date", "value"]
            out["date"] = pd.to_datetime(out["date"]).dt.date
            out["value"] = pd.to_numeric(out["value"], errors="coerce")
            out = out.dropna(subset=["value"]).sort_values("date").reset_index(drop=True)
            return out
        except Exception as e:
            print(f"  EIA attempt {attempt}/{MAX_ATTEMPTS} {series_id}: {e}")
            if attempt < MAX_ATTEMPTS:
                time.sleep(BACKOFF[attempt - 1])
    raise AcquireError(f"EIA {series_id}: all attempts failed")


# ─────────────────────── manifest + sidecar ───────────────────────

def write_artifact(df: pd.DataFrame, name: str) -> Path:
    """Write df to data/raw/commodities/<name>_daily.parquet (or _weekly).

    Returns the path.
    """
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    suffix = "_weekly" if "weekly" in name else "_daily"
    if name.endswith("_daily") or name.endswith("_weekly"):
        suffix = ""
    out = RAW_DIR / f"{name}{suffix}.parquet"
    df.to_parquet(out, index=False)
    return out


def write_sidecar(parquet_path: Path, artifact_id: str, sources: list[dict],
                  producer_script: str) -> Path:
    """Write a .lineage.yaml next to parquet_path."""
    return _lineage_mod.write_lineage_header(
        artifact_path=parquet_path,
        artifact_id=artifact_id,
        inputs=sources,
        produced_by=producer_script,
        pap_version="exploratory",
        seed=None,
    )


def register_in_manifest(parquet_path: Path, dataset_id: str, source_url: str,
                          intended_use: str, license_note: str) -> str:
    """Register the parquet in data/raw/manifest.yaml. Returns sha256."""
    h = sha256_file(parquet_path)
    entry = {
        "dataset_id": dataset_id,
        "path": str(parquet_path.relative_to(REPO)),
        "source_url": source_url,
        "fetch_date": _now_utc(),
        "sha256": h,
        "intended_use": intended_use,
        "license_note": license_note,
        "parent_repo_equivalent_id_if_any": None,
    }
    upsert_manifest(entry)
    return h


def event_window_coverage(df: pd.DataFrame, freq: str = "daily") -> tuple[int, int, float]:
    """Return (n_obs_in_event_window, n_expected_trading_days, fraction)."""
    df = df.copy()
    df["d"] = pd.to_datetime(df["date"])
    sub = df[(df["d"] >= pd.Timestamp(EVENT_WINDOW_START))
             & (df["d"] <= pd.Timestamp(EVENT_WINDOW_END))]
    if freq == "daily":
        expected = len(pd.bdate_range(EVENT_WINDOW_START, EVENT_WINDOW_END))
    elif freq == "weekly":
        expected = max(1, (pd.Timestamp(EVENT_WINDOW_END)
                           - pd.Timestamp(EVENT_WINDOW_START)).days // 7)
    else:
        expected = len(sub)
    n = len(sub)
    return n, expected, (n / expected if expected else float("nan"))


def summarize(name: str, df: pd.DataFrame, freq: str = "daily") -> None:
    n_total = len(df)
    n_ev, exp, frac = event_window_coverage(df, freq=freq)
    first = df["date"].iloc[0] if n_total else "—"
    last = df["date"].iloc[-1] if n_total else "—"
    print(f"  {name}: n={n_total} ({first} → {last}); "
          f"event-window {n_ev}/{exp} ({100 * frac:.1f}%)")
