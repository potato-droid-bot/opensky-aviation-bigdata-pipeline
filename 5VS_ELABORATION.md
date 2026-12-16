# Big Data 5 V's Calculation & Elaboration Report (OpenSky Live Aviation + METAR)

**Last Automated Run (UTC):** `2026-12-16T19:56:53.189665+00:00`  
**Collected Data Subjects:** North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace  
**Official Open Data Sources:** [OpenSky Network REST API](https://openskynetwork.github.io/opensky-api/rest.html) & [NOAA AviationWeather METAR API](https://aviationweather.gov/data/api/)  
**License:** OpenSky Research/Non-Commercial Terms & NOAA Public Domain  

---

## 1. Collected Data Subjects Breakdown

| Data Subject | Transport Mode | Region | Collected Records | Share (%) | Distinct Aircraft | Mean Speed |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **North American Airspace** | Commercial Aviation | North America | **556,796** | 51.58% | 42,591 | 514.23 km/h |
| **European Airspace** | Commercial Aviation | Europe | **255,610** | 23.68% | 15,661 | 604.74 km/h |
| **Rest of World & Oceanic Airspace** | Commercial Aviation | Global | **206,138** | 19.09% | 21,320 | 601.18 km/h |
| **Unpositioned Transponder Pings** | ADS-B Telemetry | Global | **8,435** | 0.78% | 4,366 | 720.29 km/h |
| **Asia-Pacific & Malaysia Airspace** | Commercial Aviation | Asia-Pacific | **52,593** | 4.87% | 5,998 | 639.5 km/h |

---

## 2. Live Calculated 5 V's Summary (2026-12-16)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{\text{total}}$) | **1,079,572 rows** (107.96% of 1M target) | $\sum N_i$ across all 4 collection day(s) |
| **1. Volume** | Today's Ingested Records ($N_{\text{today}}$) | **399,782 rows** | Collected on `2026-12-16` across 5 airspace regions |
| **1. Volume** | Observed Daily Average / 24h Run-Rate | **269,893** / **333,627 rec/day** | $N_{\text{total}} / D$ vs. $\lambda_{\text{sustained}} \times 24\text{h}$ |
| **1. Volume** | Projected Monthly Volume (30 Days) | **10,008,806 rows/month** | $\lambda_{\text{sustained}} \times 24\text{h} \times 30\text{d}$ |
| **1. Volume** | Projected Annual Volume (365 Days) | **121,773,811 rows/year** | $\lambda_{\text{sustained}} \times 24\text{h} \times 365\text{d}$ |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **45.953 MB** vs. **496.628 MB** (10.81x smaller) | Columnar Snappy compression ($R_c = S_{\text{JSON}} / S_{\text{Parquet}}$) |
| **2. Velocity** | Sustained Collection Velocity | **13,901.12 rec/hr** (**3.8614 rec/s**) | $N_{\text{total}} / \Delta t_{\text{elapsed}}$ across continuous operation |
| **2. Velocity** | Active API Fetch Throughput ($\lambda_{\text{fetch}}$) | **4542.49 rec/s** (2139.8 KB/s) | $N_{\text{total}} / \Delta t_{\text{fetch}}$ during active HTTP downloads |
| **3. Variety** | Multi-Source Aviation & Weather Feeds | **5 airspaces + 58 METAR logs** | OpenSky ADS-B JSON + METAR JSON/Raw Text + Static Airports |
| **3. Variety** | Schema & Format Diversity | **22 attributes / 3 formats** | Nested JSON arrays $\rightarrow$ Snappy Parquet + METAR Text |
| **4. Veracity** | Cell Completeness ($C$) | **88.62%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **94.43%** (1,019,468 unique) | Deduplicated on `(icao24, last_contact)` |
| **4. Veracity** | Global Geospatial Validity ($V_{\text{geo}}$) | **99.22%** | Checks $-90^\circ \le \text{lat} \le 90^\circ$, $-180^\circ \le \text{lon} \le 180^\circ$ |
| **5. Value** | Active Aircraft Fleet Tracked | **72,298 aircraft** | Distinct ICAO24 transponders monitored globally |
| **5. Value** | Mean Aircraft Speed & Airborne Share | **559.98 km/h** (88.66% airborne) | Derived from live ADS-B ground velocity (`velocity`) |

---

## 3. Daily & Cumulative Collection Breakdown

| Date (UTC) | Batches | Daily Records | Cumulative Records | Daily Velocity (rec/hr) | Daily Velocity (rec/s) | Est. Monthly (30d) | Est. Yearly (365d) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2026-12-13` | 9 | **193,475** | **193,475** | 8,061.46 rec/hr | 2.2393 rec/s | 5,804,250 | 70,618,375 |
| `2026-12-14` | 14 | **239,850** | **433,325** | 9,993.75 rec/hr | 2.7760 rec/s | 7,195,500 | 87,545,250 |
| `2026-12-15` | 14 | **246,465** | **679,790** | 10,269.38 rec/hr | 2.8526 rec/s | 7,393,950 | 89,959,725 |
| `2026-12-16` | 23 | **399,782** | **1,079,572** | 16,657.58 rec/hr | 4.6271 rec/s | 11,993,460 | 145,920,430 |

---

## 4. Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Global ADS-B Scale)
Polling live ADS-B aircraft state vectors across **North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace** accumulates **1,079,572 rows** so far at a sustained pace of **333,627 rows/day**, projecting to **10,008,806 rows/month** and **121,773,811 rows/year**. Storing decoded JSON state arrays in **Snappy-compressed Apache Parquet** achieves a **10.81x storage reduction** compared to row-oriented JSON.

### 2. Velocity (Continuous Stream Ingestion)
Upstream OpenSky ADS-B state vectors update every **10 seconds**. Automated polling every 30 minutes yields a sustained end-to-end collection velocity of **13,901.12 records/hour** (**3.8614 records/sec**), while active HTTP ingestion runs at **4542.49 records/sec**.

### 3. Variety (Nested ADS-B Arrays, METAR Weather Text & Airport Lookup)
The pipeline unifies **OpenSky nested JSON arrays**, **NOAA AviationWeather METAR JSON + raw meteorological text (`rawOb`)**, and **static airport coordinates** into columnar **Apache Parquet**, combining spatial coordinates, barometric/geometric altitude, kinematic vectors (`velocity`, `vertical_rate`), and callsign strings.

### 4. Veracity (Transponder Noise & Deduplication)
Real-world ADS-B receivers occasionally report unpositioned ground transponders (`latitude = null`) or repeated `last_contact` timestamps. Automated quality audits track **Completeness (88.62%)**, **Unique Transponder Updates (94.43%)**, and **Coordinate Validity (99.22%)** across every batch.

### 5. Value (Terminal Approach & Arrival Delay Prediction)
Monitoring **72,298 distinct aircraft** at a mean speed of **559.98 km/h** (88.66% airborne) enables airport ground operations to predict remaining flight approach time and arrival delays under changing METAR weather conditions.
