# Big Data 5 V's Calculation & Elaboration Report (OpenSky Live Aviation + METAR)

**Last Automated Run (UTC):** `2026-12-16T10:37:14.306780+00:00`  
**Collected Data Subjects:** North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace  
**Official Open Data Sources:** [OpenSky Network REST API](https://openskynetwork.github.io/opensky-api/rest.html) & [NOAA AviationWeather METAR API](https://aviationweather.gov/data/api/)  
**License:** OpenSky Research/Non-Commercial Terms & NOAA Public Domain  

---

## 1. Collected Data Subjects Breakdown

| Data Subject | Transport Mode | Region | Collected Records | Share (%) | Distinct Aircraft | Mean Speed |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **North American Airspace** | Commercial Aviation | North America | **421,554** | 50.25% | 36,302 | 524.81 km/h |
| **European Airspace** | Commercial Aviation | Europe | **194,696** | 23.21% | 14,487 | 608.94 km/h |
| **Rest of World & Oceanic Airspace** | Commercial Aviation | Global | **171,995** | 20.5% | 19,724 | 596.98 km/h |
| **Unpositioned Transponder Pings** | ADS-B Telemetry | Global | **6,592** | 0.79% | 3,427 | 749.43 km/h |
| **Asia-Pacific & Malaysia Airspace** | Commercial Aviation | Asia-Pacific | **44,048** | 5.25% | 5,749 | 636.31 km/h |

---

## 2. Live Calculated 5 V's Summary (2026-12-16)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{\text{total}}$) | **838,885 rows** (83.89% of 1M target) | $\sum N_i$ across all 4 collection day(s) |
| **1. Volume** | Today's Ingested Records ($N_{\text{today}}$) | **159,095 rows** | Collected on `2026-12-16` across 5 airspace regions |
| **1. Volume** | Observed Daily Average / 24h Run-Rate | **209,721** / **294,633 rec/day** | $N_{\text{total}} / D$ vs. $\lambda_{\text{sustained}} \times 24\text{h}$ |
| **1. Volume** | Projected Monthly Volume (30 Days) | **8,838,986 rows/month** | $\lambda_{\text{sustained}} \times 24\text{h} \times 30\text{d}$ |
| **1. Volume** | Projected Annual Volume (365 Days) | **107,541,001 rows/year** | $\lambda_{\text{sustained}} \times 24\text{h} \times 365\text{d}$ |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **35.841 MB** vs. **385.905 MB** (10.77x smaller) | Columnar Snappy compression ($R_c = S_{\text{JSON}} / S_{\text{Parquet}}$) |
| **2. Velocity** | Sustained Collection Velocity | **12,276.37 rec/hr** (**3.4101 rec/s**) | $N_{\text{total}} / \Delta t_{\text{elapsed}}$ across continuous operation |
| **2. Velocity** | Active API Fetch Throughput ($\lambda_{\text{fetch}}$) | **4353.45 rec/s** (2050.74 KB/s) | $N_{\text{total}} / \Delta t_{\text{fetch}}$ during active HTTP downloads |
| **3. Variety** | Multi-Source Aviation & Weather Feeds | **5 airspaces + 47 METAR logs** | OpenSky ADS-B JSON + METAR JSON/Raw Text + Static Airports |
| **3. Variety** | Schema & Format Diversity | **22 attributes / 3 formats** | Nested JSON arrays $\rightarrow$ Snappy Parquet + METAR Text |
| **4. Veracity** | Cell Completeness ($C$) | **88.59%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **94.49%** (792,689 unique) | Deduplicated on `(icao24, last_contact)` |
| **4. Veracity** | Global Geospatial Validity ($V_{\text{geo}}$) | **99.21%** | Checks $-90^\circ \le \text{lat} \le 90^\circ$, $-180^\circ \le \text{lon} \le 180^\circ$ |
| **5. Value** | Active Aircraft Fleet Tracked | **64,134 aircraft** | Distinct ICAO24 transponders monitored globally |
| **5. Value** | Mean Aircraft Speed & Airborne Share | **566.75 km/h** (88.33% airborne) | Derived from live ADS-B ground velocity (`velocity`) |

---

## 3. Daily & Cumulative Collection Breakdown

| Date (UTC) | Batches | Daily Records | Cumulative Records | Daily Velocity (rec/hr) | Daily Velocity (rec/s) | Est. Monthly (30d) | Est. Yearly (365d) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2026-12-13` | 9 | **193,475** | **193,475** | 8,061.46 rec/hr | 2.2393 rec/s | 5,804,250 | 70,618,375 |
| `2026-12-14` | 14 | **239,850** | **433,325** | 9,993.75 rec/hr | 2.7760 rec/s | 7,195,500 | 87,545,250 |
| `2026-12-15` | 14 | **246,465** | **679,790** | 10,269.38 rec/hr | 2.8526 rec/s | 7,393,950 | 89,959,725 |
| `2026-12-16` | 12 | **159,095** | **838,885** | 6,628.96 rec/hr | 1.8414 rec/s | 4,772,850 | 58,069,675 |

---

## 4. Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Global ADS-B Scale)
Polling live ADS-B aircraft state vectors across **North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace** accumulates **838,885 rows** so far at a sustained pace of **294,633 rows/day**, projecting to **8,838,986 rows/month** and **107,541,001 rows/year**. Storing decoded JSON state arrays in **Snappy-compressed Apache Parquet** achieves a **10.77x storage reduction** compared to row-oriented JSON.

### 2. Velocity (Continuous Stream Ingestion)
Upstream OpenSky ADS-B state vectors update every **10 seconds**. Automated polling every 30 minutes yields a sustained end-to-end collection velocity of **12,276.37 records/hour** (**3.4101 records/sec**), while active HTTP ingestion runs at **4353.45 records/sec**.

### 3. Variety (Nested ADS-B Arrays, METAR Weather Text & Airport Lookup)
The pipeline unifies **OpenSky nested JSON arrays**, **NOAA AviationWeather METAR JSON + raw meteorological text (`rawOb`)**, and **static airport coordinates** into columnar **Apache Parquet**, combining spatial coordinates, barometric/geometric altitude, kinematic vectors (`velocity`, `vertical_rate`), and callsign strings.

### 4. Veracity (Transponder Noise & Deduplication)
Real-world ADS-B receivers occasionally report unpositioned ground transponders (`latitude = null`) or repeated `last_contact` timestamps. Automated quality audits track **Completeness (88.59%)**, **Unique Transponder Updates (94.49%)**, and **Coordinate Validity (99.21%)** across every batch.

### 5. Value (Terminal Approach & Arrival Delay Prediction)
Monitoring **64,134 distinct aircraft** at a mean speed of **566.75 km/h** (88.33% airborne) enables airport ground operations to predict remaining flight approach time and arrival delays under changing METAR weather conditions.
