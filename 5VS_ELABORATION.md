# 5 V's Live Data Collection Report — EEM426/4 Big Data Analytics

**Course / Subject:** EEM426/4 Big Data Analytics (Semester 1, 2026/2027) — School of Electrical & Electronic Engineering, Universiti Sains Malaysia  
**Group:** Group 01  
**Project Title:** Predictive Flight Arrival ETA and Delay Risk Forecasting for Dynamic Airport Gate Allocation  
**Updated Horizon (Section F):** Short-horizon terminal approach (`15–30 min pre-touchdown`) — Q1: `mins_to_arrival` (`1–45 min`), Q2: `is_extended_approach`  
**Collection Start / Target End:** `2026-12-22 11:42 UTC` (first valid OAuth2 smoke test; scheduled hourly runs from `12:00 UTC`) → `2026-12-29` (after `03:15 UTC` daily arrivals backfill)  
**Data Sources:** OpenSky Network `/states/all` & `/flights/arrival` (OAuth2), NOAA Aviation Weather METAR (`rawOb`), OpenFlights `airports.dat`

---

## 1. Monitored Airport Hubs (Where Data Is Collected)

| ICAO | Airport Name & Location | Bounding Box (`±2.45°`) | Box Area | Collected Rows |
| :--- | :--- | :--- | :--- | :--- |
| `EGLL` | London Heathrow Airport (London, UK) | `49.02°N – 53.92°N`, `2.90°W – 2.00°E` | 24.01 sq° | **64,526** |
| `KJFK` | John F. Kennedy International Airport (New York, USA) | `38.19°N – 43.09°N`, `76.23°W – 71.33°W` | 24.01 sq° | **232,413** |

---

## 2. Live Calculated 5 V's Summary (2026-12-23)

> **Scope:** Active **60-second OAuth2 terminal-hub pipeline** (`hub_box` schema, hubs: `KJFK, EGLL`, `24.01 sq°` each).
> **Last updated (UTC):** `2026-12-23 02:40:47 UTC`

| Big Data Dimension | Calculated Metric | Value | Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Active `hub_box` Raw Rows (`N_total`) | **296,939 rows** | `12` Parquet batch(es) across `2` UTC day(s) (`2026-12-22 11:42 UTC` → `2026-12-23 02:40 UTC`) |
| **1. Volume** | Today's `hub_box` Rows (`2026-12-23`) | **29,525 rows** | Current UTC calendar day |
| **1. Volume** | Observed Daily Avg / 24h Run-Rate | 148,470 rec/day / 476,099 rec/day (50 min/hr schedule) | Actual UTC days vs. `λ_sustained × 24h` |
| **1. Volume** | `/flights/arrival` Label Rows | **2,510 flights** | `4` daily Parquet file(s) (`lastSeen` touchdown proxy) |
| **1. Volume** | Snappy Parquet vs. Compact JSON | **8.826 MB vs. 125.947 MB (14.27x smaller)** | Measured from saved Parquet vs. exact JSON byte size in `_telemetry_*.json` |
| **2. Velocity** | Configured Cadence | **60 s** poll / 50 min per hr | Daily `/flights/arrival` backfill at `03:15 UTC` |
| **2. Velocity** | Sustained Collection Velocity | **19,837.45 rec/hr** (5.5104 rec/s) | `N_total / Δt_elapsed` (`14.97 hr`, `504` polls) |
| **2. Velocity** | Mean API Latency / Credits Left | `603 ms` / `rem=2992` | From `_telemetry_*.json` headers |
| **3. Variety** | Integrated Data Sources | **4 schemas / formats** | OpenSky `/states/all` Parquet + `/flights/arrival` Parquet + NOAA METAR JSON (`14` files, `rawOb` text) + OpenFlights `airports.dat` CSV |
| **4. Veracity** | Label & Split Audit | Computed in Colab Cells 4–5 | `median_gap_s`, valid approach legs (`flights_arrival_api` vs. `on_ground_1min <= 10 km`), `lastSeen` vs. `on_ground` diff, zero-leakage leg-grouped split |
| **5. Value** | Decision Window & Targets | **15–30 min pre-touchdown** | Q1: `mins_to_arrival` (`1–45 min` RMSE/MAE vs. baselines) · Q2: `is_extended_approach` (`>5 min` over train band median) |

---

## 3. Daily & Cumulative Log

| Date (UTC) | Rows That Day | Cumulative Rows | Parquet Files | Polls | Parquet MB | Arrival Rows | METAR Files | Credits Left |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `2026-12-22` | 245,526 | **245,526** | 9 | 354 | 7.241 | 2,510 | 11 | `3292` |
| `2026-12-23` | 29,525 | **296,939** | 12 | 504 | 8.826 | 2,510 | 14 | `2992` |
