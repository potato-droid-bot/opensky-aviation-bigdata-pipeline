# Big Data 5 V's Calculation & Elaboration Report (OpenSky Live Aviation + METAR)

**Last Automated Run (UTC):** `2026-12-14T22:47:02.606007+00:00`  
**Collected Data Subjects:** North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace  
**Official Open Data Sources:** [OpenSky Network REST API](https://openskynetwork.github.io/opensky-api/rest.html) & [NOAA AviationWeather METAR API](https://aviationweather.gov/data/api/)  
**License:** OpenSky Research/Non-Commercial Terms & NOAA Public Domain  

---

## 1. Collected Data Subjects Breakdown

| Data Subject | Transport Mode | Region | Collected Records | Share (%) | Distinct Aircraft | Mean Speed |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **North American Airspace** | Commercial Aviation | North America | **221,523** | 53.21% | 26,997 | 526.41 km/h |
| **European Airspace** | Commercial Aviation | Europe | **99,512** | 23.9% | 10,962 | 615.5 km/h |
| **Rest of World & Oceanic Airspace** | Commercial Aviation | Global | **74,592** | 17.92% | 14,254 | 604.16 km/h |
| **Unpositioned Transponder Pings** | ADS-B Telemetry | Global | **3,149** | 0.76% | 1,679 | 733.33 km/h |
| **Asia-Pacific & Malaysia Airspace** | Commercial Aviation | Asia-Pacific | **17,509** | 4.21% | 3,890 | 652.45 km/h |

---

## 2. Live Calculated 5 V's Summary (2026-12-14)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{\text{total}}$) | **416,285 rows** (41.63% of 1M target) | $\sum N_i$ across all 2 collection day(s) |
| **1. Volume** | Today's Ingested Records ($N_{\text{today}}$) | **222,810 rows** | Collected on `2026-12-14` across 5 airspace regions |
| **1. Volume** | Observed Daily Average / 24h Run-Rate | **208,142** / **307,441 rec/day** | $N_{\text{total}} / D$ vs. $\lambda_{\text{sustained}} \times 24\text{h}$ |
| **1. Volume** | Projected Monthly Volume (30 Days) | **9,223,236 rows/month** | $\lambda_{\text{sustained}} \times 24\text{h} \times 30\text{d}$ |
| **1. Volume** | Projected Annual Volume (365 Days) | **112,216,038 rows/year** | $\lambda_{\text{sustained}} \times 24\text{h} \times 365\text{d}$ |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **17.68 MB** vs. **191.557 MB** (10.83x smaller) | Columnar Snappy compression ($R_c = S_{\text{JSON}} / S_{\text{Parquet}}$) |
| **2. Velocity** | Sustained Collection Velocity | **12,810.05 rec/hr** (**3.5583 rec/s**) | $N_{\text{total}} / \Delta t_{\text{elapsed}}$ across continuous operation |
| **2. Velocity** | Active API Fetch Throughput ($\lambda_{\text{fetch}}$) | **4428.24 rec/s** (2086.59 KB/s) | $N_{\text{total}} / \Delta t_{\text{fetch}}$ during active HTTP downloads |
| **3. Variety** | Multi-Source Aviation & Weather Feeds | **5 airspaces + 22 METAR logs** | OpenSky ADS-B JSON + METAR JSON/Raw Text + Static Airports |
| **3. Variety** | Schema & Format Diversity | **22 attributes / 3 formats** | Nested JSON arrays $\rightarrow$ Snappy Parquet + METAR Text |
| **4. Veracity** | Cell Completeness ($C$) | **88.63%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **94.75%** (394,412 unique) | Deduplicated on `(icao24, last_contact)` |
| **4. Veracity** | Global Geospatial Validity ($V_{\text{geo}}$) | **99.24%** | Checks $-90^\circ \le \text{lat} \le 90^\circ$, $-180^\circ \le \text{lon} \le 180^\circ$ |
| **5. Value** | Active Aircraft Fleet Tracked | **48,539 aircraft** | Distinct ICAO24 transponders monitored globally |
| **5. Value** | Mean Aircraft Speed & Airborne Share | **568.51 km/h** (88.55% airborne) | Derived from live ADS-B ground velocity (`velocity`) |

---

## 3. Daily & Cumulative Collection Breakdown

| Date (UTC) | Batches | Daily Records | Cumulative Records | Daily Velocity (rec/hr) | Daily Velocity (rec/s) | Est. Monthly (30d) | Est. Yearly (365d) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2026-12-13` | 9 | **193,475** | **193,475** | 8,061.46 rec/hr | 2.2393 rec/s | 5,804,250 | 70,618,375 |
| `2026-12-14` | 13 | **222,810** | **416,285** | 9,283.75 rec/hr | 2.5788 rec/s | 6,684,300 | 81,325,650 |

---

## 4. Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Global ADS-B Scale)
Polling live ADS-B aircraft state vectors across **North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace** accumulates **416,285 rows** so far at a sustained pace of **307,441 rows/day**, projecting to **9,223,236 rows/month** and **112,216,038 rows/year**. Storing decoded JSON state arrays in **Snappy-compressed Apache Parquet** achieves a **10.83x storage reduction** compared to row-oriented JSON.

### 2. Velocity (Continuous Stream Ingestion)
Upstream OpenSky ADS-B state vectors update every **10 seconds**. Automated polling every 30 minutes yields a sustained end-to-end collection velocity of **12,810.05 records/hour** (**3.5583 records/sec**), while active HTTP ingestion runs at **4428.24 records/sec**.

### 3. Variety (Nested ADS-B Arrays, METAR Weather Text & Airport Lookup)
The pipeline unifies **OpenSky nested JSON arrays**, **NOAA AviationWeather METAR JSON + raw meteorological text (`rawOb`)**, and **static airport coordinates** into columnar **Apache Parquet**, combining spatial coordinates, barometric/geometric altitude, kinematic vectors (`velocity`, `vertical_rate`), and callsign strings.

### 4. Veracity (Transponder Noise & Deduplication)
Real-world ADS-B receivers occasionally report unpositioned ground transponders (`latitude = null`) or repeated `last_contact` timestamps. Automated quality audits track **Completeness (88.63%)**, **Unique Transponder Updates (94.75%)**, and **Coordinate Validity (99.24%)** across every batch.

### 5. Value (Terminal Approach & Arrival Delay Prediction)
Monitoring **48,539 distinct aircraft** at a mean speed of **568.51 km/h** (88.55% airborne) enables airport ground operations to predict remaining flight approach time and arrival delays under changing METAR weather conditions.
