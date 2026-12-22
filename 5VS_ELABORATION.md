# Big Data 5 V's Calculation & Elaboration Report (OpenSky Live Aviation + METAR)

**Last Automated Run (UTC):** `2026-12-22T06:36:16.895308+00:00`  
**Collected Data Subjects:** North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace  
**Official Open Data Sources:** [OpenSky Network REST API](https://openskynetwork.github.io/opensky-api/rest.html) & [NOAA AviationWeather METAR API](https://aviationweather.gov/data/api/)  
**License:** OpenSky Research/Non-Commercial Terms & NOAA Public Domain  

---

## 1. Collected Data Subjects Breakdown

| Data Subject | Transport Mode | Region | Collected Records | Share (%) | Distinct Aircraft | Mean Speed |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **North American Airspace** | Commercial Aviation | North America | **2,269,656** | 52.32% | 68,735 | 511.71 km/h |
| **European Airspace** | Commercial Aviation | Europe | **1,007,274** | 23.22% | 21,212 | 627.43 km/h |
| **Rest of World & Oceanic Airspace** | Commercial Aviation | Global | **813,806** | 18.76% | 32,377 | 606.19 km/h |
| **Unpositioned Transponder Pings** | ADS-B Telemetry | Global | **32,039** | 0.74% | 13,905 | 736.7 km/h |
| **Asia-Pacific & Malaysia Airspace** | Commercial Aviation | Asia-Pacific | **215,556** | 4.97% | 8,636 | 633.17 km/h |

---

## 2. Live Calculated 5 V's Summary (2026-12-22)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{\text{total}}$) | **4,338,331 rows** (433.83% of 1M target) | $\sum N_i$ across all 10 collection day(s) |
| **1. Volume** | Today's Ingested Records ($N_{\text{today}}$) | **100,942 rows** | Collected on `2026-12-22` across 5 airspace regions |
| **1. Volume** | Observed Daily Average / 24h Run-Rate | **433,833** / **499,814 rec/day** | $N_{\text{total}} / D$ vs. $\lambda_{\text{sustained}} \times 24\text{h}$ |
| **1. Volume** | Projected Monthly Volume (30 Days) | **14,994,418 rows/month** | $\lambda_{\text{sustained}} \times 24\text{h} \times 30\text{d}$ |
| **1. Volume** | Projected Annual Volume (365 Days) | **182,432,081 rows/year** | $\lambda_{\text{sustained}} \times 24\text{h} \times 365\text{d}$ |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **183.749 MB** vs. **1996.105 MB** (10.86x smaller) | Columnar Snappy compression ($R_c = S_{\text{JSON}} / S_{\text{Parquet}}$) |
| **2. Velocity** | Sustained Collection Velocity | **20,825.58 rec/hr** (**5.7849 rec/s**) | $N_{\text{total}} / \Delta t_{\text{elapsed}}$ across continuous operation |
| **2. Velocity** | Active API Fetch Throughput ($\lambda_{\text{fetch}}$) | **5018.34 rec/s** (2364.4 KB/s) | $N_{\text{total}} / \Delta t_{\text{fetch}}$ during active HTTP downloads |
| **3. Variety** | Multi-Source Aviation & Weather Feeds | **5 airspaces + 229 METAR logs** | OpenSky ADS-B JSON + METAR JSON/Raw Text + Static Airports |
| **3. Variety** | Schema & Format Diversity | **22 attributes / 3 formats** | Nested JSON arrays $\rightarrow$ Snappy Parquet + METAR Text |
| **4. Veracity** | Cell Completeness ($C$) | **88.7%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **94.41%** (4,095,805 unique) | Deduplicated on `(icao24, last_contact)` |
| **4. Veracity** | Global Geospatial Validity ($V_{\text{geo}}$) | **99.26%** | Checks $-90^\circ \le \text{lat} \le 90^\circ$, $-180^\circ \le \text{lon} \le 180^\circ$ |
| **5. Value** | Active Aircraft Fleet Tracked | **109,406 aircraft** | Distinct ICAO24 transponders monitored globally |
| **5. Value** | Mean Aircraft Speed & Airborne Share | **564.0 km/h** (89.08% airborne) | Derived from live ADS-B ground velocity (`velocity`) |

---

## 3. Daily & Cumulative Collection Breakdown

| Date (UTC) | Batches | Daily Records | Cumulative Records | Daily Velocity (rec/hr) | Daily Velocity (rec/s) | Est. Monthly (30d) | Est. Yearly (365d) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2026-12-13` | 9 | **193,475** | **193,475** | 8,061.46 rec/hr | 2.2393 rec/s | 5,804,250 | 70,618,375 |
| `2026-12-14` | 14 | **239,850** | **433,325** | 9,993.75 rec/hr | 2.7760 rec/s | 7,195,500 | 87,545,250 |
| `2026-12-15` | 14 | **246,465** | **679,790** | 10,269.38 rec/hr | 2.8526 rec/s | 7,393,950 | 89,959,725 |
| `2026-12-16` | 30 | **552,023** | **1,231,813** | 23,000.96 rec/hr | 6.3892 rec/s | 16,560,690 | 201,488,395 |
| `2026-12-17` | 30 | **582,494** | **1,814,307** | 24,270.58 rec/hr | 6.7418 rec/s | 17,474,820 | 212,610,310 |
| `2026-12-18` | 31 | **635,568** | **2,449,875** | 26,482.00 rec/hr | 7.3561 rec/s | 19,067,040 | 231,982,320 |
| `2026-12-19` | 40 | **740,947** | **3,190,822** | 30,872.79 rec/hr | 8.5758 rec/s | 22,228,410 | 270,445,655 |
| `2026-12-20` | 33 | **576,482** | **3,767,304** | 24,020.08 rec/hr | 6.6722 rec/s | 17,294,460 | 210,415,930 |
| `2026-12-21` | 26 | **470,085** | **4,237,389** | 19,586.88 rec/hr | 5.4408 rec/s | 14,102,550 | 171,581,025 |
| `2026-12-22` | 7 | **100,942** | **4,338,331** | 4,205.92 rec/hr | 1.1683 rec/s | 3,028,260 | 36,843,830 |

---

## 4. Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Global ADS-B Scale)
Polling live ADS-B aircraft state vectors across **North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace** accumulates **4,338,331 rows** so far at a sustained pace of **499,814 rows/day**, projecting to **14,994,418 rows/month** and **182,432,081 rows/year**. Storing decoded JSON state arrays in **Snappy-compressed Apache Parquet** achieves a **10.86x storage reduction** compared to row-oriented JSON.

### 2. Velocity (Continuous Stream Ingestion)
Upstream OpenSky ADS-B state vectors update every **10 seconds**. Automated polling every 30 minutes yields a sustained end-to-end collection velocity of **20,825.58 records/hour** (**5.7849 records/sec**), while active HTTP ingestion runs at **5018.34 records/sec**.

### 3. Variety (Nested ADS-B Arrays, METAR Weather Text & Airport Lookup)
The pipeline unifies **OpenSky nested JSON arrays**, **NOAA AviationWeather METAR JSON + raw meteorological text (`rawOb`)**, and **static airport coordinates** into columnar **Apache Parquet**, combining spatial coordinates, barometric/geometric altitude, kinematic vectors (`velocity`, `vertical_rate`), and callsign strings.

### 4. Veracity (Transponder Noise & Deduplication)
Real-world ADS-B receivers occasionally report unpositioned ground transponders (`latitude = null`) or repeated `last_contact` timestamps. Automated quality audits track **Completeness (88.7%)**, **Unique Transponder Updates (94.41%)**, and **Coordinate Validity (99.26%)** across every batch.

### 5. Value (Terminal Approach & Arrival Delay Prediction)
Monitoring **109,406 distinct aircraft** at a mean speed of **564.0 km/h** (89.08% airborne) enables airport ground operations to predict remaining flight approach time and arrival delays under changing METAR weather conditions.
