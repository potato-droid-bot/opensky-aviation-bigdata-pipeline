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
| `EGLL` | London Heathrow Airport (London, UK) | `49.02°N – 53.92°N`, `2.90°W – 2.00°E` | 24.01 sq° | **176,265** |
| `KJFK` | John F. Kennedy International Airport (New York, USA) | `38.19°N – 43.09°N`, `76.23°W – 71.33°W` | 24.01 sq° | **303,890** |

---

## 2. Live Calculated 5 V's Summary (2026-12-23)

> **Scope:** Active **60-second OAuth2 terminal-hub pipeline** (`hub_box` schema, hubs: `KJFK, EGLL`, `24.01 sq°` each).
> **Last updated (UTC):** `2026-12-23 14:37:44 UTC`

| Big Data Dimension | Calculated Metric | Value | Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Active `hub_box` Raw Rows (`N_total`) | **480,155 rows** | `23` Parquet batch(es) across `2` UTC day(s) (`2026-12-22 11:42 UTC` → `2026-12-23 14:37 UTC`) |
| **1. Volume** | Today's `hub_box` Rows (`2026-12-23`) | **212,741 rows** | Current UTC calendar day |
| **1. Volume** | Observed Daily Avg / 24h Run-Rate | 240,078 rec/day / 428,121 rec/day (50 min/hr schedule) | Actual UTC days vs. `λ_sustained × 24h` |
| **1. Volume** | `/flights/arrival` Label Rows | **3,754 flights** | `6` daily Parquet file(s) (`lastSeen` touchdown proxy) |
| **1. Volume** | Snappy Parquet vs. Compact JSON | **14.539 MB vs. 203.471 MB (14.00x smaller)** | Measured from saved Parquet vs. exact JSON byte size in `_telemetry_*.json` |
| **2. Velocity** | Configured Cadence | **60 s** poll / 50 min per hr | Daily `/flights/arrival` backfill at `03:15 UTC` |
| **2. Velocity** | Sustained Collection Velocity | **17,838.39 rec/hr** (4.9551 rec/s) | `N_total / Δt_elapsed` (`26.92 hr`, `1,054` polls) |
| **2. Velocity** | Mean API Latency / Credits Left | `565 ms` / `rem=3722` | From `_telemetry_*.json` headers |
| **3. Variety** | Integrated Data Sources | **4 schemas / formats** | OpenSky `/states/all` Parquet + `/flights/arrival` Parquet + NOAA METAR JSON (`25` files, `rawOb` text) + OpenFlights `airports.dat` CSV |
| **4. Veracity** | Label & Split Audit | Computed in Colab Cells 4–5 | `median_gap_s`, valid approach legs (`flights_arrival_api` vs. `on_ground_1min <= 10 km`), `lastSeen` vs. `on_ground` diff, zero-leakage leg-grouped split |
| **5. Value** | Decision Window & Targets | **15–30 min pre-touchdown** | Q1: `mins_to_arrival` (`1–45 min` RMSE/MAE vs. baselines) · Q2: `is_extended_approach` (`>5 min` over train band median) |

---

## 3. Daily & Cumulative Log

| Date (UTC) | Rows That Day | Cumulative Rows | Parquet Files | Polls | Parquet MB | Arrival Rows | METAR Files | Credits Left |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `2026-12-22` | 245,526 | **245,526** | 9 | 354 | 7.241 | 2,510 | 11 | `3292` |
| `2026-12-23` | 212,741 | **480,155** | 23 | 1,054 | 14.539 | 3,754 | 25 | `3722` |
