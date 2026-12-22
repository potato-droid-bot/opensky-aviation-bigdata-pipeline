## 2. Live Calculated 5 V's Summary (2026-12-22)

> **Scope:** Active **60-second OAuth2 terminal-hub pipeline** (`hub_box` schema, hubs: `KJFK, EGLL`, `24.01 sq°` each).
> **Last updated (UTC):** `2026-12-22 11:20:08 UTC`

| Big Data Dimension | Calculated Metric | Value | Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Active `hub_box` Raw Rows (`N_total`) | **0 rows** | `0` Parquet batch(es) across `0` UTC day(s) (`N/A` → `N/A`) |
| **1. Volume** | Today's `hub_box` Rows (`2026-12-22`) | **0 rows** | Current UTC calendar day |
| **1. Volume** | Observed Daily Avg / 24h Run-Rate | 0 rec/day / Accumulating (need >= 1 hr span) | Actual UTC days vs. `λ_sustained × 24h` |
| **1. Volume** | `/flights/arrival` Label Rows | **0 flights** | `0` daily Parquet file(s) (`lastSeen` touchdown proxy) |
| **1. Volume** | Snappy Parquet vs. Compact JSON | 0.000 MB Parquet | Measured from saved Parquet vs. exact JSON byte size in `_telemetry_*.json` |
| **2. Velocity** | Configured Cadence | **60 s** poll / 50 min per hr | Daily `/flights/arrival` backfill at `03:15 UTC` |
| **2. Velocity** | Sustained Collection Velocity | Accumulating (need >= 3 min span) | `N_total / Δt_elapsed` (`0.00 hr`, `0` polls) |
| **2. Velocity** | Mean API Latency / Credits Left | `0 ms` / `rem=N/A` | From `_telemetry_*.json` headers |
| **3. Variety** | Integrated Data Sources | **4 schemas / formats** | OpenSky `/states/all` Parquet + `/flights/arrival` Parquet + NOAA METAR JSON (`2` files, `rawOb` text) + OpenFlights `airports.dat` CSV |
| **4. Veracity** | Label & Split Audit | Computed in Colab Cells 4–5 | `median_gap_s`, valid approach legs (`flights_arrival_api` vs. `on_ground_1min <= 10 km`), `lastSeen` vs. `on_ground` diff, zero-leakage leg-grouped split |
| **5. Value** | Decision Window & Targets | **15–30 min pre-touchdown** | Q1: `mins_to_arrival` (`1–45 min` RMSE/MAE vs. baselines) · Q2: `is_extended_approach` (`>5 min` over train band median) |
