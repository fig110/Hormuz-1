"""
GATE 1 — fetch the long-history node series from primary sources.

Fetches via curl GETs of documented data exports (NOT a scrape; FRED's CSV read
hangs under stdlib urllib in this sandbox, so curl is used — same endpoints):
  - FRED keyless public CSV (fredgraph.csv?id=...): VIXCLS, 6 FX, IR14270 (LBMA
    gold), and the 4 FRED energy nodes — from 2018-01-01 through latest.
  - matteoiacoviello.com: the Caldara-Iacoviello daily GPR (data_gpr_daily_recent.xls).

NO value is fabricated. FRED "." missing markers are dropped, never interpolated.
On any blocked/empty fetch the script FAILS LOUD naming the series + source and
substitutes nothing. Each series is written to data/raw/gate1/<id>.parquet with a
<id>.parquet.provenance.md sidecar; an aligned wide panel is written to
data/raw/gate1/panel_levels.csv for the R estimation; and the DATA_PROVENANCE rows
are emitted to data/raw/gate1/_provenance_rows.md.

Run: python3 connectedness/code/experiments/gate1_fetch.py
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import subprocess
from datetime import date
from pathlib import Path

import pandas as pd

CONN = Path(__file__).resolve().parents[2]
OUT = CONN / "data" / "raw" / "gate1"
START = "2018-01-01"
FETCH_DATE = date.today().isoformat()

FRED = {
    "VIXCLS": "CBOE Volatility Index (VIX), daily close",
    "DEXJPUS": "USD/JPY (yen per USD)",
    "DEXUSEU": "USD per EUR",
    "DEXCAUS": "CAD per USD",
    "DEXUSUK": "USD per GBP",
    "DEXSZUS": "CHF per USD",
    "DEXUSAL": "USD per AUD",
    "IR14270": "LBMA Gold Price PM, USD/oz (long history)",
    "DCOILBRENTEU": "Brent crude spot, USD/bbl",
    "DCOILWTICO": "WTI crude spot, USD/bbl",
    "DDFUELNYH": "NY Harbor ULSD diesel spot, USD/gal",
    "DHHNGSP": "Henry Hub natural gas spot, USD/MMBtu",
}
GPR_URL = "https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls"


def _get(url: str, timeout: int = 10, rounds: int = 40) -> bytes:
    """HTTP GET via curl (documented HTTP client; a plain GET of a CSV/xls data
    export — NOT a scraper). The FRED keyless graph host flaps on a minutes
    timescale: in a good window it returns 200 in <1s; in a bad window HTTP/2 fails
    with exit 92 (stream PROTOCOL_ERROR) and HTTP/1.1 with exit 28 (timeout). So we
    persist: each round tries HTTP/2 then HTTP/1.1 with a short timeout, backing off,
    until a good window is caught. Raises only after sustained failure across all
    rounds (caller then fails loud — no value substituted, ever)."""
    import time
    last = None
    base = ["curl", "-sS", "--fail", "--max-time", str(timeout),
            "-A", "Mozilla/5.0 connectedness/1.0"]
    for k in range(rounds):
        for ver in ([], ["--http1.1"]):   # HTTP/2 default, then HTTP/1.1
            try:
                r = subprocess.run(base + ver + [url], capture_output=True, check=True)
                if r.stdout:
                    return r.stdout
            except subprocess.CalledProcessError as e:
                last = e
        time.sleep(min(2 + k * 0.5, 8))   # backoff, capped
    raise (last or RuntimeError("empty response"))


def fail(series: str, source: str, exc: Exception | None = None):
    raise SystemExit(
        f"\n{'='*70}\nDATA UNAVAILABLE — cannot fetch: {series}\n"
        f"Primary source: {source}\nNO value is substituted; fix egress/credentials and re-run.\n"
        f"{('Underlying error: '+repr(exc)) if exc else ''}\n{'='*70}\n"
    )


def _fetch_fred_keyed(sid: str) -> pd.Series:
    """Stable route: FRED keyed JSON API (api.stlouisfed.org) — does not flap like the
    keyless graph host. Used when FRED_API_KEY is set. Key redacted from all errors."""
    key = os.environ["FRED_API_KEY"]
    url = (f"https://api.stlouisfed.org/fred/series/observations?series_id={sid}"
           f"&observation_start={START}&api_key={key}&file_type=json")
    safe = url.replace(key, "***")
    try:
        raw = _get(url, timeout=30, rounds=4)
    except (subprocess.CalledProcessError, OSError, RuntimeError) as e:
        fail(f"FRED {sid} [keyed API]", safe, RuntimeError(repr(e).replace(key, "***")))
    obs = json.loads(raw).get("observations") or fail(f"FRED {sid} [keyed empty]", safe)
    idx = pd.to_datetime([o["date"] for o in obs])
    val = pd.to_numeric([o.get("value") for o in obs], errors="coerce")  # FRED '.' -> NaN
    s = pd.Series(val, index=idx, name=sid).dropna().astype(float)        # drop missing, never interpolate
    if s.empty:
        fail(f"FRED {sid} [keyed empty]", safe)
    return s


def fetch_fred(sid: str) -> pd.Series:
    """Keyed JSON API when FRED_API_KEY is set (stable host); else the keyless graph
    CSV (flaky — persistent-retried). Neither is a scrape; both are documented FRED
    data endpoints. No value is ever fabricated."""
    if os.environ.get("FRED_API_KEY"):
        return _fetch_fred_keyed(sid)
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd={START}"
    try:
        raw = _get(url).decode("utf-8")
    except (subprocess.CalledProcessError, OSError, RuntimeError) as e:
        fail(f"FRED {sid}", url, e)
    df = pd.read_csv(io.StringIO(raw))
    dcol, vcol = df.columns[0], df.columns[1]
    df[dcol] = pd.to_datetime(df[dcol])
    df[vcol] = pd.to_numeric(df[vcol], errors="coerce")          # FRED '.' -> NaN
    s = df.dropna(subset=[vcol]).set_index(dcol)[vcol].astype(float)  # drop missing, never interpolate
    if s.empty:
        fail(f"FRED {sid} [empty]", url)
    s.name = sid
    return s


def fetch_gpr() -> pd.Series:
    try:
        raw = _get(GPR_URL)
    except (subprocess.CalledProcessError, OSError, RuntimeError) as e:
        fail("GPR daily (Caldara-Iacoviello)", GPR_URL, e)
    df = pd.read_excel(io.BytesIO(raw))
    dcol = [c for c in df.columns if str(c).lower().startswith("date")][0]
    gcol = [c for c in df.columns if str(c).upper() == "GPRD"][0]
    df[dcol] = pd.to_datetime(df[dcol])
    s = df.dropna(subset=[gcol]).set_index(dcol)[gcol].astype(float)
    s = s[s.index >= pd.Timestamp(START)]
    if s.empty:
        fail("GPR daily [empty]", GPR_URL)
    s.name = "GPRD"
    return s


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    series: dict[str, pd.Series] = {}
    prov_rows = ["| series_id | primary_source | method | coverage | sha256 (prefix) | reused/new |",
                 "|---|---|---|---|---|---|"]
    for sid, name in FRED.items():
        s = fetch_fred(sid)
        series[sid] = s
        p = OUT / f"{sid}.parquet"
        s.rename("value").reset_index().rename(columns={s.index.name or "index": "date"}).to_parquet(p)
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        cov = f"{s.index.min().date()}..{s.index.max().date()}"
        (OUT / f"{sid}.parquet.provenance.md").write_text(
            f"# Provenance — {sid}.parquet\n\n- **series_id**: {sid}\n- **human_name**: {name}\n"
            f"- **primary_source**: FRED {sid}\n- **method**: FRED keyless public CSV "
            f"(fredgraph.csv?id={sid}&cosd={START})\n- **fetch_date**: {FETCH_DATE}\n"
            f"- **coverage**: {cov} ({len(s)} obs)\n- **sha256**: `{h}`\n"
            f"- **missing-value handling**: FRED '.' dropped, never interpolated\n"
            f"- **status**: NEW (fetched for Gate 1)\n")
        prov_rows.append(f"| `{sid}` ({name}) | FRED {sid} | keyless CSV | {cov} | `{h[:12]}…` | NEW |")
        print(f"  fetched FRED {sid}: {cov} ({len(s)} obs)")

    g = fetch_gpr()
    series["GPRD"] = g
    p = OUT / "GPRD.parquet"
    g.rename("value").reset_index().rename(columns={g.index.name or "index": "date"}).to_parquet(p)
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    cov = f"{g.index.min().date()}..{g.index.max().date()}"
    (OUT / "GPRD.parquet.provenance.md").write_text(
        f"# Provenance — GPRD.parquet\n\n- **series_id**: GPRD\n"
        f"- **human_name**: Caldara-Iacoviello daily Geopolitical Risk index\n"
        f"- **primary_source**: {GPR_URL}\n- **method**: documented file download (.xls), col GPRD\n"
        f"- **fetch_date**: {FETCH_DATE}\n- **coverage**: {cov} ({len(g)} obs)\n"
        f"- **sha256**: `{h}`\n- **status**: NEW (fetched for Gate 1)\n")
    prov_rows.append(f"| `GPRD` (Caldara-Iacoviello daily GPR) | matteoiacoviello.com xls | file download | {cov} | `{h[:12]}…` | NEW |")
    print(f"  fetched GPR daily: {cov} ({len(g)} obs)")

    # aligned wide panel of LEVELS (R computes returns); inner-join on common dates
    wide = pd.concat(series.values(), axis=1)
    wide.columns = list(series.keys())
    wide.index.name = "date"
    wide.to_csv(OUT / "panel_levels.csv")
    (OUT / "_provenance_rows.md").write_text("\n".join(prov_rows) + "\n")
    print(f"\nwrote {len(series)} series + panel_levels.csv ({wide.shape[0]} dates x {wide.shape[1]} nodes) to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
