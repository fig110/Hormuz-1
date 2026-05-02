"""
Master acquisition script for all 7 blueprint data blocks.

Usage:
    python acquire_all.py [--block A] [--block B] [--all] [--dry-run]

Each block function downloads data, computes sha256, and updates manifest.yaml.
SEED = 20260501 for any sampling.

Status: STUB — functions are scaffolded; downloads require API keys / access.
"""

import argparse
import hashlib
import sys
import json
from datetime import date, datetime
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "data" / "raw"
MANIFEST = RAW / "manifest.yaml"
LOG = RAW / "acquisition_log.md"
SEED = 20260501


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest() -> dict:
    if not MANIFEST.exists():
        return {"files": []}
    with open(MANIFEST) as f:
        return yaml.safe_load(f) or {"files": []}


def save_manifest(data: dict):
    with open(MANIFEST, "w") as f:
        yaml.dump(data, f, default_flow_style=False, sort_keys=False)


def register_file(manifest: dict, entry: dict):
    """Add or update a file entry in manifest. Entry must have 'path' field."""
    existing = [e for e in manifest["files"] if e.get("path") == entry["path"]]
    if existing:
        existing[0].update(entry)
    else:
        manifest["files"].append(entry)


def log_failure(series: str, url: str, error: str):
    with open(LOG, "a") as f:
        f.write(f"\n| {datetime.utcnow().date()} | {series} | {url} | {error} | — |\n")


# ---------------------------------------------------------------------------
# Block A: Identification series
# ---------------------------------------------------------------------------

def acquire_block_a(dry_run=False):
    """AIS transits, JWC circulars, MOVE, OVX, Brent intraday."""
    print("Block A: Identification series")
    manifest = load_manifest()

    # --- OVX from FRED ---
    try:
        print("  Acquiring OVX from FRED...")
        if not dry_run:
            import pandas_datareader as pdr
            ovx = pdr.get_data_fred("OVXCLS", start="2019-01-01", end="2026-04-30")
            out = RAW / "A" / "ovx_daily.parquet"
            out.parent.mkdir(exist_ok=True)
            ovx.to_parquet(out)
            h = sha256_file(out)
            register_file(manifest, {
                "path": str(out.relative_to(REPO)),
                "tag": "ovx_index",
                "source_url": "https://fred.stlouisfed.org/series/OVXCLS",
                "fetch_date": date.today().isoformat(),
                "sha256": h,
                "intended_use": "Control variable W_t (oil volatility)",
                "license_note": "FRED public data; St. Louis Fed terms of use"
            })
            print(f"    DONE sha256={h[:16]}...")
        else:
            print("    [dry-run] would fetch OVX from FRED")
    except Exception as e:
        log_failure("OVX", "https://fred.stlouisfed.org/series/OVXCLS", str(e))
        print(f"    FAILED: {e}")

    # --- MOVE from FRED ---
    try:
        print("  Acquiring MOVE index from FRED...")
        if not dry_run:
            import pandas_datareader as pdr
            move = pdr.get_data_fred("MOVE", start="2019-01-01", end="2026-04-30")
            out = RAW / "A" / "move_daily.parquet"
            out.parent.mkdir(exist_ok=True)
            move.to_parquet(out)
            h = sha256_file(out)
            register_file(manifest, {
                "path": str(out.relative_to(REPO)),
                "tag": "move_index",
                "source_url": "https://fred.stlouisfed.org/series/MOVE",
                "fetch_date": date.today().isoformat(),
                "sha256": h,
                "intended_use": "Control variable W_t (Treasury volatility)",
                "license_note": "FRED public data"
            })
            print(f"    DONE sha256={h[:16]}...")
        else:
            print("    [dry-run] would fetch MOVE from FRED")
    except Exception as e:
        log_failure("MOVE", "https://fred.stlouisfed.org/series/MOVE", str(e))
        print(f"    FAILED: {e}")

    # --- Brent daily from EIA ---
    try:
        print("  Acquiring Brent daily from EIA...")
        if not dry_run:
            import requests
            url = "https://api.eia.gov/v2/petroleum/pri/fut/data/?frequency=daily&data[0]=value&facets[series][]=RBRTE&start=2019-01-01&end=2026-04-30&sort[0][column]=period&sort[0][direction]=asc&length=5000"
            r = requests.get(url, timeout=30)
            r.raise_for_status()
            import pandas as pd
            data = r.json()["response"]["data"]
            df = pd.DataFrame(data)
            out = RAW / "A" / "brent_daily.parquet"
            out.parent.mkdir(exist_ok=True)
            df.to_parquet(out)
            h = sha256_file(out)
            register_file(manifest, {
                "path": str(out.relative_to(REPO)),
                "tag": "brent_daily",
                "source_url": url,
                "fetch_date": date.today().isoformat(),
                "sha256": h,
                "intended_use": "Intraday Brent substitute; control variable",
                "license_note": "EIA public data; open license"
            })
            print(f"    DONE sha256={h[:16]}...")
        else:
            print("    [dry-run] would fetch Brent from EIA API")
    except Exception as e:
        log_failure("Brent", "https://api.eia.gov/", str(e))
        print(f"    FAILED: {e}")

    # AIS and JWC require manual / institutional data access
    print("  AIS Hormuz transits: requires institutional access (EMSA or MarineCadastre)")
    print("    → Log data request in acquisition_log.md")
    register_file(manifest, {
        "path": "data/raw/A/ais_hormuz.parquet",
        "tag": "ais_hormuz",
        "source_url": "[VERIFY: EMSA or MarineCadastre URL]",
        "fetch_date": "PENDING",
        "sha256": "PENDING",
        "intended_use": "Primary treatment variable X_t construction",
        "license_note": "[VERIFY: institutional agreement required for EMSA]"
    })

    print("  JWC/JWLA circulars: scrape from JWC website or BIMCO")
    print("    → [VERIFY: confirm JWC circular access method]")
    register_file(manifest, {
        "path": "data/raw/A/jwc_circulars.parquet",
        "tag": "jwc_circulars",
        "source_url": "[VERIFY: JWC website URL]",
        "fetch_date": "PENDING",
        "sha256": "PENDING",
        "intended_use": "JWC_binary_t instrument construction",
        "license_note": "[VERIFY: JWC terms]"
    })

    save_manifest(manifest)
    print("Block A: manifest updated")


# ---------------------------------------------------------------------------
# Block B: Outcome series
# ---------------------------------------------------------------------------

def acquire_block_b(dry_run=False):
    """WAI, IPI, Eurocoin, HICP, STOXX 600, iTraxx Crossover."""
    print("Block B: Outcome series")
    manifest = load_manifest()

    # WAI — Bundesbank online statistics
    print("  WAI: Bundesbank online statistics (manual download required)")
    print("    URL: https://www.bundesbank.de/en/statistics/sets-of-indicators/foreign-trade-indicators")
    register_file(manifest, {
        "path": "data/raw/B/bundesbank_wai.parquet",
        "tag": "bundesbank_wai",
        "source_url": "[VERIFY: Bundesbank WAI series direct URL]",
        "fetch_date": "PENDING",
        "sha256": "PENDING",
        "intended_use": "Primary weekly outcome y_t (trade activity index)",
        "license_note": "Deutsche Bundesbank open data; Deutsche Bundesbank terms apply"
    })

    # Eurostat IPI
    try:
        print("  IPI: Eurostat (via eurostat package or manual download)...")
        if not dry_run:
            try:
                import eurostat
                ipi = eurostat.get_data_df("sts_inpr_m", filter_pars={"geo": "EA"})
                out = RAW / "B" / "eurostat_ipi.parquet"
                out.parent.mkdir(exist_ok=True)
                ipi.to_parquet(out)
                h = sha256_file(out)
                register_file(manifest, {
                    "path": str(out.relative_to(REPO)),
                    "tag": "eurostat_ipi",
                    "source_url": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/sts_inpr_m",
                    "fetch_date": date.today().isoformat(),
                    "sha256": h,
                    "intended_use": "Monthly outcome y_t (industrial production)",
                    "license_note": "Eurostat open data; CC BY 4.0"
                })
                print(f"    DONE sha256={h[:16]}...")
            except ImportError:
                print("    eurostat package not installed; registering as PENDING")
                register_file(manifest, {
                    "path": "data/raw/B/eurostat_ipi.parquet",
                    "tag": "eurostat_ipi",
                    "source_url": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/sts_inpr_m",
                    "fetch_date": "PENDING",
                    "sha256": "PENDING",
                    "intended_use": "Monthly outcome y_t (industrial production)",
                    "license_note": "Eurostat open data; CC BY 4.0"
                })
        else:
            print("    [dry-run] would fetch IPI from Eurostat")
    except Exception as e:
        log_failure("IPI", "https://ec.europa.eu/eurostat/", str(e))
        print(f"    FAILED: {e}")

    # STOXX 600
    print("  STOXX 600: requires Bloomberg/Refinitiv or manual download from Stooq")
    print("    Stooq free alternative: https://stooq.com/q/d/l/?s=^stoxx&i=d")
    register_file(manifest, {
        "path": "data/raw/B/stoxx600.parquet",
        "tag": "stoxx600",
        "source_url": "https://stooq.com/q/d/l/?s=^stoxx&i=d",
        "fetch_date": "PENDING",
        "sha256": "PENDING",
        "intended_use": "Daily outcome y_t (broad European equity)",
        "license_note": "Stooq free data; educational/research use"
    })

    # iTraxx Crossover
    print("  iTraxx Crossover: Markit registration required")
    register_file(manifest, {
        "path": "data/raw/B/itraxx_crossover.parquet",
        "tag": "itraxx_crossover",
        "source_url": "[VERIFY: Markit iTraxx portal URL after registration]",
        "fetch_date": "PENDING",
        "sha256": "PENDING",
        "intended_use": "Control variable W_t (credit risk proxy, replaces sovereign CDS)",
        "license_note": "Markit; research/non-commercial registration required"
    })

    # Eurocoin
    register_file(manifest, {
        "path": "data/raw/B/eurocoin.parquet",
        "tag": "eurocoin",
        "source_url": "[VERIFY: CEPR Eurocoin download URL]",
        "fetch_date": "PENDING",
        "sha256": "PENDING",
        "intended_use": "Appendix monthly activity proxy",
        "license_note": "[VERIFY: CEPR terms]"
    })

    # HICP flash
    register_file(manifest, {
        "path": "data/raw/B/hicp_flash.parquet",
        "tag": "hicp_flash",
        "source_url": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hicp_manr",
        "fetch_date": "PENDING",
        "sha256": "PENDING",
        "intended_use": "MIDAS inflation anchor series",
        "license_note": "Eurostat open data; CC BY 4.0"
    })

    save_manifest(manifest)
    print("Block B: manifest updated")


# ---------------------------------------------------------------------------
# Blocks C–G: Stub entries
# ---------------------------------------------------------------------------

def acquire_blocks_cfg(dry_run=False):
    """Register PENDING entries for Blocks C-G."""
    print("Blocks C-G: registering PENDING entries")
    manifest = load_manifest()

    pending = [
        # Block C: Network
        ("data/raw/C/oecd_icio_2025.zip", "oecd_icio",
         "https://stats.oecd.org/wbos/fileview2.aspx?IDFile=ICIO2025",
         "OECD ICIO 2025 (76 × 45); Leontief inversion, chokepoint centrality"),
        ("data/raw/C/adb_mrio_2024.zip", "adb_mrio",
         "https://mrio.adbmrio.org/",
         "ADB MRIO 2024; cross-check Ω matrix"),
        # Block D: Elasticities
        ("data/raw/D/atalay_2017_replication.zip", "atalay_replication",
         "https://www.aeaweb.org/articles?id=10.1257/mac.20150175",
         "Atalay (2017) σ_eff primary source; download from AEJ replication package"),
        # Block E: Reserves
        ("data/raw/E/eia_spr.parquet", "eia_spr",
         "https://www.eia.gov/petroleum/supply/weekly/",
         "US SPR levels; weekly; OOS event control"),
        # Block F: Distributional
        ("data/raw/F/eu_silc_request.md", "eu_silc_request",
         "https://ec.europa.eu/eurostat/web/microdata/european-union-statistics-on-income-and-living-conditions",
         "EU-SILC microdata; formal access request submitted"),
        ("data/raw/F/wid_world.parquet", "wid_world",
         "https://wid.world/data/",
         "WID.world distributional accounts; distributional welfare appendix"),
        # Block G: Placebo events
        ("data/raw/G/suez2021_ais.parquet", "suez2021_ais",
         "https://marinecadastre.gov/ais/",
         "Suez 2021 AIS corridor data; OOS replication S41"),
        ("data/raw/G/bab_el_mandeb_ukmto.parquet", "bab_el_mandeb",
         "https://www.ukmto.org/",
         "Bab-el-Mandeb UKMTO incidents; OOS replication S42"),
    ]

    for path, tag, url, use in pending:
        register_file(manifest, {
            "path": path,
            "tag": tag,
            "source_url": url,
            "fetch_date": "PENDING",
            "sha256": "PENDING",
            "intended_use": use,
            "license_note": "[VERIFY: check source terms]"
        })

    save_manifest(manifest)
    print("Blocks C-G: manifest updated with PENDING entries")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Acquire raw data for Binding Bottlenecks project")
    parser.add_argument("--block", action="append", choices=list("ABCDEFG") + ["cfg"],
                        help="Which block(s) to acquire (default: all)")
    parser.add_argument("--all", action="store_true", help="Acquire all blocks")
    parser.add_argument("--dry-run", action="store_true", help="Print what would be done without downloading")
    args = parser.parse_args()

    blocks = set(args.block or [])
    if args.all or not blocks:
        blocks = {"A", "B", "cfg"}

    if "A" in blocks:
        acquire_block_a(dry_run=args.dry_run)

    if "B" in blocks:
        acquire_block_b(dry_run=args.dry_run)

    if "cfg" in blocks or any(b in blocks for b in "CDEFG"):
        acquire_blocks_cfg(dry_run=args.dry_run)

    print("\nAcquisition complete. Check data/raw/manifest.yaml for PENDING entries.")
    print("Run code/gates/gate1_check.py to verify readiness.")


if __name__ == "__main__":
    main()
