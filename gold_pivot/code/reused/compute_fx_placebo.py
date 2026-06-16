"""
Within-FX placebo computation (flagship).

Reads the raw FRED FX parquets (data/raw/fx/), normalizes ALL pairs to a
common convention — the log change in the value of the USD against each
currency, so POSITIVE = USD APPRECIATION (= that currency depreciates
against USD) — and computes the event-window move on the same window
basis as the commodity panel.

Convention normalization (the load-bearing sign step):
  Define USD-strength index for each pair:
    foreign_per_usd = True  (DEXJPUS, DEXSZUS, DEXCAUS):
        raw value already = foreign units per USD = USD strength.
        usd_strength_t = value_t
    foreign_per_usd = False (DEXUSEU, DEXUSUK, DEXUSAL):
        raw value = USD per foreign unit; USD strength = reciprocal.
        usd_strength_t = 1 / value_t
  USD-appreciation log return over the window:
    dlog_usd = log( usd_strength_event_mean / usd_strength_pre_anchor )
  Positive dlog_usd  => USD appreciated vs that currency
                     => that currency DEPRECIATED vs USD.

Window basis (identical to the commodity panel):
  pre-anchor   = last close <= 2026-02-27
  event level  = mean close over 2026-03-02 .. 2026-03-06 (5 sessions)

Placebo trio: CAD, JPY, EUR. Predicted signs:
  Net-oil-import dose-response: importer currencies depreciate vs USD
    (positive dlog_usd) in proportion to net-import exposure; the
    exporter currency (CAD) appreciates vs USD (negative dlog_usd).
      -> CAD: dlog_usd < 0 ; EUR: dlog_usd > 0 ; JPY: dlog_usd > 0
  Safe-haven flight: JPY (and CHF) appreciate vs USD on risk-off
    (negative dlog_usd for JPY). EUR ambiguous; CAD risk-on/commodity FX
    tends to depreciate vs USD on risk-off (positive dlog_usd).
      -> JPY: dlog_usd < 0  (OPPOSITE of dose-response for JPY -> horse race)

Outputs (code/10_fx/outputs/):
  fx_placebo_event_window.csv   per-currency raw levels + usd_strength +
                                dlog_usd + predicted/realized signs
  fx_placebo_summary.txt        human-readable verdict scaffold

Run: python3 code/10_fx/compute_fx_placebo.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "code" / "utils"))
from lineage import write_lineage_header  # noqa: E402

RAW_FX = REPO / "data" / "raw" / "fx"
OUT = HERE / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

PRE_ANCHOR_CUTOFF = pd.Timestamp("2026-02-27")
EVENT_FIRST = pd.Timestamp("2026-03-02")
EVENT_LAST = pd.Timestamp("2026-03-06")

# placebo trio with convention + exposure metadata
# (currency, dataset_id, foreign_per_usd, exposure_class, net_import_metric)
TRIO = [
    ("CAD", "fx_cad_usd_fred", True,  "net exporter",  "crude net exports ~+4.2 mb/d (2024)"),
    ("EUR", "fx_usd_eur_fred", False, "net importer",  "oil import dependency 96.6% (2024)"),
    ("JPY", "fx_jpy_usd_fred", True,  "high importer", "oil import reliance 97% (2022)"),
]


def usd_strength(df: pd.DataFrame, foreign_per_usd: bool) -> pd.DataFrame:
    df = df.copy()
    df["d"] = pd.to_datetime(df["date"])
    df["usd_strength"] = df["value"] if foreign_per_usd else 1.0 / df["value"]
    return df


def window_move(df: pd.DataFrame) -> dict:
    pre = df[df["d"] <= PRE_ANCHOR_CUTOFF]
    ev = df[(df["d"] >= EVENT_FIRST) & (df["d"] <= EVENT_LAST)]
    pre_raw = float(pre.iloc[-1]["value"])
    pre_usd = float(pre.iloc[-1]["usd_strength"])
    ev_raw = float(ev["value"].mean())
    ev_usd = float(ev["usd_strength"].mean())
    dlog_usd = float(np.log(ev_usd / pre_usd))
    return {"pre_raw": pre_raw, "pre_usd_strength": pre_usd,
            "event_raw_mean": ev_raw, "event_usd_strength_mean": ev_usd,
            "dlog_usd_appreciation": dlog_usd,
            "pct_usd_appreciation": 100.0 * (np.exp(dlog_usd) - 1.0),
            "n_event": int(len(ev))}


def predicted_signs(currency: str) -> dict:
    # sign of dlog_usd (USD appreciation) predicted by each hypothesis
    # "+" => currency depreciates vs USD ; "-" => currency appreciates vs USD
    dose = {"CAD": "-", "EUR": "+", "JPY": "+"}        # net-import dose-response
    haven = {"CAD": "+", "EUR": "?", "JPY": "-"}        # safe-haven flight
    return {"dose_response": dose[currency], "safe_haven": haven[currency]}


def main() -> int:
    rows = []
    for cur, dsid, fpu, cls, metric in TRIO:
        p = RAW_FX / f"{dsid}.parquet"
        if not p.exists():
            print(f"  MISSING {p} — run acquire_fx.py first"); return 1
        df = usd_strength(pd.read_parquet(p), fpu)
        mv = window_move(df)
        realized = "+" if mv["dlog_usd_appreciation"] > 0 else "-"
        pred = predicted_signs(cur)
        rows.append({
            "currency": cur, "dataset_id": dsid, "foreign_per_usd": fpu,
            "exposure_class": cls, "net_import_metric": metric,
            **mv,
            "realized_sign_usd_appreciation": realized,
            "predicted_dose_response": pred["dose_response"],
            "predicted_safe_haven": pred["safe_haven"],
            "matches_dose_response": realized == pred["dose_response"],
            "matches_safe_haven": (realized == pred["safe_haven"]) if pred["safe_haven"] != "?" else None,
        })
    panel = pd.DataFrame(rows)
    panel.to_csv(OUT / "fx_placebo_event_window.csv", index=False)

    write_lineage_header(
        artifact_path=OUT / "fx_placebo_event_window.csv",
        artifact_id="flagship_fx_placebo_event_window",
        inputs=[{"source": f"this_repo_dataset_id:{dsid}",
                 "sha256": "see data/raw/manifest.yaml",
                 "role": f"{cur} raw FRED series (USD-appreciation normalized in-script)"}
                for cur, dsid, *_ in TRIO],
        produced_by="code/10_fx/compute_fx_placebo.py",
        pap_version="exploratory",
        seed=None,
    )

    # console + summary
    n_dose = int(panel["matches_dose_response"].sum())
    lines = []
    lines.append("WITHIN-FX PLACEBO — event-window USD-appreciation moves")
    lines.append("=" * 64)
    lines.append("Convention: positive dlog_usd = USD appreciation = currency depreciates vs USD")
    lines.append("Window: pre-anchor <=2026-02-27 ; event mean 2026-03-02..03-06")
    lines.append("")
    hdr = f"{'cur':4s} {'class':14s} {'dlog_usd':>9s} {'pct':>7s} {'real':>4s} {'dose':>5s} {'haven':>6s} {'->dose?':>7s}"
    lines.append(hdr)
    for _, r in panel.iterrows():
        lines.append(f"{r['currency']:4s} {r['exposure_class']:14s} "
                     f"{r['dlog_usd_appreciation']:+9.4f} {r['pct_usd_appreciation']:+7.2f} "
                     f"{r['realized_sign_usd_appreciation']:>4s} {r['predicted_dose_response']:>5s} "
                     f"{r['predicted_safe_haven']:>6s} {str(bool(r['matches_dose_response'])):>7s}")
    lines.append("")
    lines.append(f"Dose-response matches: {n_dose}/3")
    if n_dose == 3:
        lines.append("Exact-sign-test framing: all three match -> binomial p = (1/2)^3 = 0.125 (trio alone).")
    lines.append(f"JPY horse race: realized={panel.loc[panel.currency=='JPY','realized_sign_usd_appreciation'].iloc[0]} "
                 f"(dose predicts +, safe-haven predicts -).")
    summary = "\n".join(lines)
    (OUT / "fx_placebo_summary.txt").write_text(summary + "\n")
    print(summary)

    write_lineage_header(
        artifact_path=OUT / "fx_placebo_summary.txt",
        artifact_id="flagship_fx_placebo_summary",
        inputs=[{"source": "upstream_artifact_id:flagship_fx_placebo_event_window",
                 "sha256": "see lineage (same run)",
                 "role": "placebo panel summarized"}],
        produced_by="code/10_fx/compute_fx_placebo.py",
        pap_version="exploratory",
        seed=None,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
