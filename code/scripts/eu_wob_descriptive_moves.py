"""EU Weekly Oil Bulletin descriptive moves for BAM and Suez (Tier-2 narrative
only; not used in any hypothesis test). PI-authorized descriptive content
(A1.2/A1.3 mechanics retained; PAP S9 / manuscript S5).

PRE-REGISTERED CONSTRUCTION (mirrors the flagship's event-window convention,
adapted to weekly data): pre-anchor = last available weekly observation on or
before the event window start; event mean = mean of weekly observations inside
the window (BAM: 2024-02-21 -> 5 sessions approx = through 2024-02-28; Suez:
2021-03-23 -> 2021-04-30, per the committed windows in
code/03_estimate/daily_lp_iv/run_event_replications.py). Uses the "Prices wo
taxes" (pre-tax) sheet -- the economically cleaner series, net of sticky
administered excise/VAT -- diesel (automotive gas oil) and heating gasoil
columns. Descriptive only: no inference computed.

Source: energy.ec.europa.eu Weekly Oil Bulletin historical file, fetched
2026-07-15 (see docs/verification/ for provenance filing).

Run: python3 code/scripts/eu_wob_descriptive_moves.py
"""
from __future__ import annotations

import hashlib
import urllib.request
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "results" / "exploratory" / "followon_scoping"
RAW = REPO / "data" / "raw" / "followon"
RAW.mkdir(parents=True, exist_ok=True)

URL = "https://energy.ec.europa.eu/document/download/906e60ca-8b6a-44e7-8589-652854d2fd3f_en"
DEST = RAW / "eu_weekly_oil_bulletin_historical.xlsx"

WINDOWS = {
    "bam_2024": (pd.Timestamp("2024-02-14"), pd.Timestamp("2024-02-21"), pd.Timestamp("2024-02-28")),
    "suez_2021": (pd.Timestamp("2021-03-15"), pd.Timestamp("2021-03-22"), pd.Timestamp("2021-04-30")),
}


def main() -> None:
    if not DEST.exists():
        req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (research; provenance fetch)"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        if not data.startswith(b"PK"):
            raise SystemExit(f"FAIL LOUD: response is not a valid XLSX ({len(data)} bytes)")
        DEST.write_bytes(data)
    h = hashlib.sha256(DEST.read_bytes()).hexdigest()
    print(f"file sha256: {h}")

    wb = openpyxl.load_workbook(DEST, read_only=True, data_only=True)
    ws = wb["Prices wo taxes"]
    rows = [r for r in ws.iter_rows(values_only=True) if isinstance(r[0], pd.Timestamp.__mro__[0])]
    # header row 0 is columns; data rows have datetime in col 0
    import datetime
    data_rows = [r[:6] for r in ws.iter_rows(values_only=True)
                if isinstance(r[0], datetime.datetime)]
    df = pd.DataFrame(data_rows, columns=["date", "ctr", "euro95", "diesel", "heating_oil", "fuel_oil_1"])
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")

    results = []
    for label, (pre_start, win_start, win_end) in WINDOWS.items():
        pre = df[(df["date"] >= pre_start) & (df["date"] < win_start)]
        win = df[(df["date"] >= win_start) & (df["date"] <= win_end)]
        for col in ["diesel", "heating_oil"]:
            pre_val = float(pre[col].iloc[-1]) if len(pre) else None
            win_val = float(win[col].mean()) if len(win) else None
            dlog = float(np.log(win_val / pre_val)) if pre_val and win_val else None
            results.append({"event": label, "series": col, "pre_anchor_date": str(pre["date"].iloc[-1].date()) if len(pre) else None,
                           "pre_value": pre_val, "window_mean": win_val, "dlog": dlog})
    out = pd.DataFrame(results)
    out.to_csv(OUT / "eu_wob_descriptive_moves.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
