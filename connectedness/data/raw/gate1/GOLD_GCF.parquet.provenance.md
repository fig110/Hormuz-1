# Provenance — GOLD_GCF.parquet

- **series_id**: GOLD_GCF
- **human_name**: COMEX gold continuous front-month, daily close
- **primary_source**: Yahoo Finance ticker GC=F
- **method**: Yahoo chart JSON data export (v8/finance/chart)
- **fetch_date**: 2026-06-21
- **coverage**: 2018-01-02..2026-06-19 (2129 obs)
- **sha256**: `e0683c9284bcf81a72d46a1fc4b0cff025b048704b7320a40cb08439d189bc19`
- **missing-value handling**: null closes dropped, never interpolated
- **note**: FRED has no usable daily gold spot (LBMA daily discontinued; IR14270 is a monthly index) — Yahoo GC=F is the daily long-history source.
- **status**: NEW (fetched for Gate 1)
