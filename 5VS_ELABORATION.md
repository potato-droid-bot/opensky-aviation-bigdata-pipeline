# Big Data 5 V's Calculation & Elaboration Report (OpenSky Live Aviation + METAR)

**Last Automated Run (UTC):** `2026-12-18T00:22:24.853381+00:00`  
**Collected Data Subjects:** North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace  
**Official Open Data Sources:** [OpenSky Network REST API](https://openskynetwork.github.io/opensky-api/rest.html) & [NOAA AviationWeather METAR API](https://aviationweather.gov/data/api/)  
**License:** OpenSky Research/Non-Commercial Terms & NOAA Public Domain  

---

## 1. Collected Data Subjects Breakdown

| Data Subject | Transport Mode | Region | Collected Records | Share (%) | Distinct Aircraft | Mean Speed |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **North American Airspace** | Commercial Aviation | North America | **986,325** | 53.79% | 51,564 | 505.65 km/h |
| **European Airspace** | Commercial Aviation | Europe | **403,969** | 22.03% | 17,289 | 609.19 km/h |
| **Rest of World & Oceanic Airspace** | Commercial Aviation | Global | **344,834** | 18.81% | 25,062 | 597.14 km/h |
| **Unpositioned Transponder Pings** | ADS-B Telemetry | Global | **13,695** | 0.75% | 6,883 | 717.54 km/h |
| **Asia-Pacific & Malaysia Airspace** | Commercial Aviation | Asia-Pacific | **84,681** | 4.62% | 6,840 | 641.08 km/h |

---

## 2. Live Calculated 5 V's Summary (2026-12-18)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{\text{total}}$) | **1,833,504 rows** (183.35% of 1M target) | $\sum N_i$ across all 6 collection day(s) |
| **1. Volume** | Today's Ingested Records ($N_{\text{today}}$) | **19,197 rows** | Collected on `2026-12-18` across 5 airspace regions |
| **1. Volume** | Observed Daily Average / 24h Run-Rate | **305,584** / **414,796 rec/day** | $N_{\text{total}} / D$ vs. $\lambda_{\text{sustained}} \times 24\text{h}$ |
| **1. Volume** | Projected Monthly Volume (30 Days) | **12,443,875 rows/month** | $\lambda_{\text{sustained}} \times 24\text{h} \times 30\text{d}$ |
| **1. Volume** | Projected Annual Volume (365 Days) | **151,400,482 rows/year** | $\lambda_{\text{sustained}} \times 24\text{h} \times 365\text{d}$ |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **77.715 MB** vs. **843.797 MB** (10.86x smaller) | Columnar Snappy compression ($R_c = S_{\text{JSON}} / S_{\text{Parquet}}$) |
| **2. Velocity** | Sustained Collection Velocity | **17,283.16 rec/hr** (**4.8009 rec/s**) | $N_{\text{total}} / \Delta t_{\text{elapsed}}$ across continuous operation |
| **2. Velocity** | Active API Fetch Throughput ($\lambda_{\text{fetch}}$) | **4807.48 rec/s** (2265.55 KB/s) | $N_{\text{total}} / \Delta t_{\text{fetch}}$ during active HTTP downloads |
| **3. Variety** | Multi-Source Aviation & Weather Feeds | **5 airspaces + 96 METAR logs** | OpenSky ADS-B JSON + METAR JSON/Raw Text + Static Airports |
| **3. Variety** | Schema & Format Diversity | **22 attributes / 3 formats** | Nested JSON arrays $\rightarrow$ Snappy Parquet + METAR Text |
| **4. Veracity** | Cell Completeness ($C$) | **88.65%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **94.38%** (1,730,486 unique) | Deduplicated on `(icao24, last_contact)` |
| **4. Veracity** | Global Geospatial Validity ($V_{\text{geo}}$) | **99.25%** | Checks $-90^\circ \le \text{lat} \le 90^\circ$, $-180^\circ \le \text{lon} \le 180^\circ$ |
| **5. Value** | Active Aircraft Fleet Tracked | **84,806 aircraft** | Distinct ICAO24 transponders monitored globally |
| **5. Value** | Mean Aircraft Speed & Airborne Share | **553.51 km/h** (88.85% airborne) | Derived from live ADS-B ground velocity (`velocity`) |

---

## 3. Daily & Cumulative Collection Breakdown

| Date (UTC) | Batches | Daily Records | Cumulative Records | Daily Velocity (rec/hr) | Daily Velocity (rec/s) | Est. Monthly (30d) | Est. Yearly (365d) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2026-12-13` | 9 | **193,475** | **193,475** | 8,061.46 rec/hr | 2.2393 rec/s | 5,804,250 | 70,618,375 |
| `2026-12-14` | 14 | **239,850** | **433,325** | 9,993.75 rec/hr | 2.7760 rec/s | 7,195,500 | 87,545,250 |
| `2026-12-15` | 14 | **246,465** | **679,790** | 10,269.38 rec/hr | 2.8526 rec/s | 7,393,950 | 89,959,725 |
| `2026-12-16` | 30 | **552,023** | **1,231,813** | 23,000.96 rec/hr | 6.3892 rec/s | 16,560,690 | 201,488,395 |
| `2026-12-17` | 30 | **582,494** | **1,814,307** | 24,270.58 rec/hr | 6.7418 rec/s | 17,474,820 | 212,610,310 |
| `2026-12-18` | 1 | **19,197** | **1,833,504** | 799.88 rec/hr | 0.2222 rec/s | 575,910 | 7,006,905 |

---

## 4. Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Global ADS-B Scale)
Polling live ADS-B aircraft state vectors across **North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace** accumulates **1,833,504 rows** so far at a sustained pace of **414,796 rows/day**, projecting to **12,443,875 rows/month** and **151,400,482 rows/year**. Storing decoded JSON state arrays in **Snappy-compressed Apache Parquet** achieves a **10.86x storage reduction** compared to row-oriented JSON.

### 2. Velocity (Continuous Stream Ingestion)
Upstream OpenSky ADS-B state vectors update every **10 seconds**. Automated polling every 30 minutes yields a sustained end-to-end collection velocity of **17,283.16 records/hour** (**4.8009 records/sec**), while active HTTP ingestion runs at **4807.48 records/sec**.

### 3. Variety (Nested ADS-B Arrays, METAR Weather Text & Airport Lookup)
The pipeline unifies **OpenSky nested JSON arrays**, **NOAA AviationWeather METAR JSON + raw meteorological text (`rawOb`)**, and **static airport coordinates** into columnar **Apache Parquet**, combining spatial coordinates, barometric/geometric altitude, kinematic vectors (`velocity`, `vertical_rate`), and callsign strings.

### 4. Veracity (Transponder Noise & Deduplication)
Real-world ADS-B receivers occasionally report unpositioned ground transponders (`latitude = null`) or repeated `last_contact` timestamps. Automated quality audits track **Completeness (88.65%)**, **Unique Transponder Updates (94.38%)**, and **Coordinate Validity (99.25%)** across every batch.

### 5. Value (Terminal Approach & Arrival Delay Prediction)
Monitoring **84,806 distinct aircraft** at a mean speed of **553.51 km/h** (88.85% airborne) enables airport ground operations to predict remaining flight approach time and arrival delays under changing METAR weather conditions.
