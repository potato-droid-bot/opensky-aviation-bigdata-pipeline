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
| `EGLL` | London Heathrow Airport (London, UK) | `49.02°N – 53.92°N`, `2.90°W – 2.00°E` | 24.01 sq° | **56,446** |
| `KJFK` | John F. Kennedy International Airport (New York, USA) | `38.19°N – 43.09°N`, `76.23°W – 71.33°W` | 24.01 sq° | **163,023** |

---

## 2. Live Calculated 5 V's Summary (2026-12-22)

> **Scope:** Active **60-second OAuth2 terminal-hub pipeline** (`hub_box` schema, hubs: `KJFK, EGLL`, `24.01 sq°` each).
> **Last updated (UTC):** `2026-12-22 22:14:32 UTC`

| Big Data Dimension | Calculated Metric | Value | Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Active `hub_box` Raw Rows (`N_total`) | **219,469 rows** | `8` Parquet batch(es) across `1` UTC day(s) (`2026-12-22 11:42 UTC` → `2026-12-22 22:14 UTC`) |
| **1. Volume** | Today's `hub_box` Rows (`2026-12-22`) | **219,469 rows** | Current UTC calendar day |
| **1. Volume** | Observed Daily Avg / 24h Run-Rate | 219,469 rec/day / 500,188 rec/day (50 min/hr schedule) | Actual UTC days vs. `λ_sustained × 24h` |
| **1. Volume** | `/flights/arrival` Label Rows | **2,510 flights** | `4` daily Parquet file(s) (`lastSeen` touchdown proxy) |
| **1. Volume** | Snappy Parquet vs. Compact JSON | **6.474 MB vs. 93.056 MB (14.37x smaller)** | Measured from saved Parquet vs. exact JSON byte size in `_telemetry_*.json` |
| **2. Velocity** | Configured Cadence | **60 s** poll / 50 min per hr | Daily `/flights/arrival` backfill at `03:15 UTC` |
| **2. Velocity** | Sustained Collection Velocity | **20,841.16 rec/hr** (5.7892 rec/s) | `N_total / Δt_elapsed` (`10.53 hr`, `304` polls) |
| **2. Velocity** | Mean API Latency / Credits Left | `642 ms` / `rem=3392` | From `_telemetry_*.json` headers |
| **3. Variety** | Integrated Data Sources | **4 schemas / formats** | OpenSky `/states/all` Parquet + `/flights/arrival` Parquet + NOAA METAR JSON (`10` files, `rawOb` text) + OpenFlights `airports.dat` CSV |
| **4. Veracity** | Label & Split Audit | Computed in Colab Cells 4–5 | `median_gap_s`, valid approach legs (`flights_arrival_api` vs. `on_ground_1min <= 10 km`), `lastSeen` vs. `on_ground` diff, zero-leakage leg-grouped split |
| **5. Value** | Decision Window & Targets | **15–30 min pre-touchdown** | Q1: `mins_to_arrival` (`1–45 min` RMSE/MAE vs. baselines) · Q2: `is_extended_approach` (`>5 min` over train band median) |

---

## 3. Daily & Cumulative Log

| Date (UTC) | Rows That Day | Cumulative Rows | Parquet Files | Polls | Parquet MB | Arrival Rows | METAR Files | Credits Left |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `2026-12-22` | 219,469 | **219,469** | 8 | 304 | 6.474 | 2,510 | 10 | `3392` |
