"""
Shared utilities for the NEW gold-pivot experiments (E1-E7).

Design rule (binding): these scripts NEVER fabricate, interpolate, or substitute
a data value. Every external series is fetched from its primary source at run
time. If the environment cannot reach the source, the fetch FAILS LOUDLY with a
message naming the missing series and the exact source — it does not fall back to
a cached, synthetic, or guessed value.

The actual data fetch + result is deferred to a network-enabled environment
(FRED / Stooq / Yahoo are blocked in the assembly sandbox). On such a machine,
`pip install -r requirements.txt` then run each E*.py.

Event-window convention (matches the reused Tier-0 results):
  pre-anchor = last close on or before 2026-02-27
  event window = 2026-03-02 .. 2026-03-06 (mean)
"""
from __future__ import annotations

import io
import json
import os
import sys
import urllib.parse
import urllib.request
import urllib.error
from datetime import date

import pandas as pd

PRE_ANCHOR = pd.Timestamp("2026-02-27")
EVENT_FIRST = pd.Timestamp("2026-03-02")
EVENT_LAST = pd.Timestamp("2026-03-06")

# Two documented, auditable FRED data routes (NEITHER is a scrape):
#   1. Keyless public CSV — no API key, but the graph host is filtered/blocked in
#      some sandboxes (the HTTPS read hangs even though TCP connects).
#   2. Keyed JSON API (api.stlouisfed.org) — requires FRED_API_KEY; this is the
#      primary route when a key is present. https://fred.stlouisfed.org/docs/api/fred/
FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
FRED_API = "https://api.stlouisfed.org/fred/series/observations"


class DataUnavailable(RuntimeError):
    """Raised when a required external series cannot be fetched. Never swallowed
    and never replaced with a substitute value."""


def fail_loud(series_label: str, source_hint: str, exc: Exception | None = None) -> "DataUnavailable":
    msg = (
        f"\n{'='*70}\n"
        f"DATA UNAVAILABLE — cannot fetch: {series_label}\n"
        f"Primary source to fetch from: {source_hint}\n"
        f"This environment's network egress is restricted (FRED/Stooq/Yahoo "
        f"return 403 in the assembly sandbox).\n"
        f"Run this script on a network-enabled machine. NO value is substituted.\n"
        f"{('Underlying error: ' + repr(exc)) if exc else ''}\n"
        f"{'='*70}\n"
    )
    return DataUnavailable(msg)


def _fetch_fred_keyless(series_id: str, label: str) -> pd.Series:
    """Keyless public-CSV route. Fails loud on any network/parse failure."""
    url = FRED_CSV.format(sid=series_id)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as e:
        raise fail_loud(f"FRED:{series_id} ({label})", f"FRED series id {series_id}: {url}", e)
    try:
        df = pd.read_csv(io.StringIO(raw))
        datecol, valcol = df.columns[0], df.columns[1]
        df[datecol] = pd.to_datetime(df[datecol])
        df[valcol] = pd.to_numeric(df[valcol], errors="coerce")
        s = df.dropna(subset=[valcol]).set_index(datecol)[valcol].astype(float)
        s.name = series_id
    except Exception as e:  # noqa: BLE001 - a malformed payload is also a data gap
        raise fail_loud(f"FRED:{series_id} ({label}) [parse]", f"FRED series id {series_id}: {url}", e)
    if s.empty:
        raise fail_loud(f"FRED:{series_id} ({label}) [empty]", f"FRED series id {series_id}: {url}")
    return s


def _fetch_fred_keyed(series_id: str, api_key: str, label: str) -> pd.Series:
    """Keyed JSON-API route (api.stlouisfed.org). Documented, auditable; used when
    FRED_API_KEY is present. Fails loud on any network/parse failure; the key is
    redacted from every error message."""
    params = urllib.parse.urlencode(
        {"series_id": series_id, "api_key": api_key, "file_type": "json"}
    )
    url = f"{FRED_API}?{params}"
    safe = url.replace(api_key, "***")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "gold_pivot/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError, ValueError) as e:
        emsg = repr(e).replace(api_key, "***")
        raise fail_loud(
            f"FRED:{series_id} ({label}) [keyed API]",
            f"FRED API observations for {series_id}: {safe}",
            RuntimeError(emsg),
        )
    obs = payload.get("observations")
    if not obs:
        raise fail_loud(f"FRED:{series_id} ({label}) [keyed API empty]",
                        f"FRED API observations for {series_id}: {safe}")
    idx = pd.to_datetime([o["date"] for o in obs])
    vals = pd.to_numeric([o.get("value") for o in obs], errors="coerce")  # FRED missing = '.'
    s = pd.Series(vals, index=idx, name=series_id).dropna().astype(float)
    if s.empty:
        raise fail_loud(f"FRED:{series_id} ({label}) [keyed API empty]",
                        f"FRED API observations for {series_id}: {safe}")
    return s


def fetch_fred(series_id: str, *, label: str | None = None) -> pd.Series:
    """Fetch a daily FRED series as a date-indexed float Series. Never returns a
    fabricated value. Routes through the keyed JSON API when FRED_API_KEY is set
    (the only FRED host reachable in this environment); otherwise tries the
    keyless public CSV and, on failure, fails loud naming BOTH the missing key and
    the blocked endpoint."""
    label = label or series_id
    api_key = os.environ.get("FRED_API_KEY")
    if api_key:
        return _fetch_fred_keyed(series_id, api_key, label)
    try:
        return _fetch_fred_keyless(series_id, label)
    except DataUnavailable as e:
        raise DataUnavailable(
            f"\n{'='*70}\n"
            f"DATA UNAVAILABLE — cannot fetch: FRED:{series_id} ({label})\n"
            f"NO FRED_API_KEY is set, AND the keyless public CSV endpoint is not "
            f"reachable from this environment.\n"
            f"To fetch: provision a free FRED API key as the env var FRED_API_KEY "
            f"(https://fred.stlouisfed.org/docs/api/api_key.html) — the keyed host "
            f"api.stlouisfed.org IS reachable here — OR open egress to "
            f"fred.stlouisfed.org's graph CSV endpoint.\n"
            f"NO value is substituted.\n"
            f"Underlying keyless error: {e}\n"
            f"{'='*70}\n"
        ) from e


def event_window_return(s: pd.Series, *, log: bool = True) -> dict:
    """Event-window move vs pre-anchor, on a date-indexed level series."""
    pre = s[s.index <= PRE_ANCHOR]
    ev = s[(s.index >= EVENT_FIRST) & (s.index <= EVENT_LAST)]
    if pre.empty or ev.empty:
        raise fail_loud("event-window slice", "series does not cover 2026-02-27..2026-03-06")
    import numpy as np
    pre_val = float(pre.iloc[-1])
    ev_val = float(ev.mean())
    move = float(np.log(ev_val / pre_val)) if log else (ev_val - pre_val)
    return {"pre": pre_val, "event_mean": ev_val, "move": move, "n_event": int(len(ev))}


def require_network_or_explain() -> None:
    """Print the standing deferral note. Called by each E*.py under --help/--dry-run."""
    print(
        "This experiment fetches external data at run time and is DEFERRED to a "
        "network-enabled environment.\nIn the assembly sandbox the fetch fails "
        "loud by design (no value is substituted)."
    )


def stamp() -> str:
    return f"run attempted {date.today().isoformat()}"


if __name__ == "__main__":
    require_network_or_explain()
    sys.exit(0)
