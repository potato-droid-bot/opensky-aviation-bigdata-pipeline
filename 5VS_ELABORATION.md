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
| `EGLL` | London Heathrow Airport (London, UK) | `49.02°N – 53.92°N`, `2.90°W – 2.00°E` | 24.01 sq° | **1,828,227** |
| `KJFK` | John F. Kennedy International Airport (New York, USA) | `38.19°N – 43.09°N`, `76.23°W – 71.33°W` | 24.01 sq° | **2,758,389** |

---

## 2. Live Calculated 5 V's Summary (2027-01-02)

> **Scope:** Active **60-second OAuth2 terminal-hub pipeline** (`hub_box` schema, hubs: `KJFK, EGLL`, `24.01 sq°` each).
> **Last updated (UTC):** `2027-01-02 11:13:14 UTC`

| Big Data Dimension | Calculated Metric | Value | Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Active `hub_box` Raw Rows (`N_total`) | **4,586,616 rows** | `253` Parquet batch(es) across `12` UTC day(s) (`2026-12-22 11:42 UTC` → `2027-01-02 11:13 UTC`) |
| **1. Volume** | Today's `hub_box` Rows (`2027-01-02`) | **115,501 rows** | Current UTC calendar day |
| **1. Volume** | Observed Daily Avg / 24h Run-Rate | 382,218 rec/day / 417,740 rec/day (50 min/hr schedule) | Actual UTC days vs. `λ_sustained × 24h` |
| **1. Volume** | `/flights/arrival` Label Rows | **15,331 flights** | `26` daily Parquet file(s) (`lastSeen` touchdown proxy) |
| **1. Volume** | Snappy Parquet vs. Compact JSON | **141.892 MB vs. 1943.863 MB (13.70x smaller)** | Measured from saved Parquet vs. exact JSON byte size in `_telemetry_*.json` |
| **2. Velocity** | Configured Cadence | **60 s** poll / 50 min per hr | Daily `/flights/arrival` backfill at `03:15 UTC` |
| **2. Velocity** | Sustained Collection Velocity | **17,405.85 rec/hr** (4.8350 rec/s) | `N_total / Δt_elapsed` (`263.51 hr`, `12,554` polls) |
| **2. Velocity** | Mean API Latency / Credits Left | `559 ms` / `rem=1616` | From `_telemetry_*.json` headers |
| **3. Variety** | Integrated Data Sources | **4 schemas / formats** | OpenSky `/states/all` Parquet + `/flights/arrival` Parquet + NOAA METAR JSON (`252` files, `rawOb` text) + OpenFlights `airports.dat` CSV |
| **4. Veracity** | Label & Split Audit | Computed in Colab Cells 4–5 | `median_gap_s`, valid approach legs (`flights_arrival_api` vs. `on_ground_1min <= 10 km`), `lastSeen` vs. `on_ground` diff, zero-leakage leg-grouped split |
| **5. Value** | Decision Window & Targets | **15–30 min pre-touchdown** | Q1: `mins_to_arrival` (`1–45 min` RMSE/MAE vs. baselines) · Q2: `is_extended_approach` (`>5 min` over train band median) |

---

## 3. Daily & Cumulative Log

| Date (UTC) | Rows That Day | Cumulative Rows | Parquet Files | Polls | Parquet MB | Arrival Rows | METAR Files | Credits Left |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `2026-12-22` | 245,526 | **245,526** | 9 | 354 | 7.241 | 2,510 | 11 | `3292` |
| `2026-12-23` | 443,182 | **710,596** | 32 | 1,504 | 21.595 | 3,754 | 34 | `2822` |
| `2026-12-24` | 350,732 | **1,078,330** | 56 | 2,704 | 33.015 | 4,973 | 58 | `2814` |
| `2026-12-25` | 249,559 | **1,338,611** | 80 | 3,904 | 41.487 | 6,101 | 82 | `2826` |
| `2026-12-26` | 446,079 | **1,796,489** | 104 | 5,104 | 55.580 | 7,075 | 105 | `2844` |
| `2026-12-27` | 517,649 | **2,333,684** | 128 | 6,304 | 71.916 | 8,156 | 129 | `2828` |
| `2026-12-28` | 353,493 | **2,705,990** | 150 | 7,404 | 83.479 | 9,377 | 151 | `2910` |
| `2026-12-29` | 398,311 | **3,118,268** | 170 | 8,404 | 96.246 | 10,545 | 170 | `2812` |
| `2026-12-30` | 440,387 | **3,575,228** | 194 | 9,604 | 110.447 | 11,760 | 193 | `2822` |
| `2026-12-31` | 459,409 | **4,054,031** | 218 | 10,804 | 125.206 | 12,979 | 217 | `2812` |
| `2027-01-01` | 388,165 | **4,454,687** | 241 | 11,954 | 137.715 | 14,188 | 240 | `2816` |
| `2027-01-02` | 115,501 | **4,586,616** | 253 | 12,554 | 141.892 | 15,331 | 252 | `1616` |
