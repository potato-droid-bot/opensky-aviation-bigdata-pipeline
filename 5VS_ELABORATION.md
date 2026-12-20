# Big Data 5 V's Calculation & Elaboration Report (OpenSky Live Aviation + METAR)

**Last Automated Run (UTC):** `2026-12-20T05:28:47.441048+00:00`  
**Collected Data Subjects:** North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace  
**Official Open Data Sources:** [OpenSky Network REST API](https://openskynetwork.github.io/opensky-api/rest.html) & [NOAA AviationWeather METAR API](https://aviationweather.gov/data/api/)  
**License:** OpenSky Research/Non-Commercial Terms & NOAA Public Domain  

---

## 1. Collected Data Subjects Breakdown

| Data Subject | Transport Mode | Region | Collected Records | Share (%) | Distinct Aircraft | Mean Speed |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **North American Airspace** | Commercial Aviation | North America | **1,763,926** | 53.35% | 62,533 | 508.57 km/h |
| **European Airspace** | Commercial Aviation | Europe | **743,153** | 22.48% | 19,752 | 622.94 km/h |
| **Rest of World & Oceanic Airspace** | Commercial Aviation | Global | **615,398** | 18.61% | 29,913 | 604.99 km/h |
| **Unpositioned Transponder Pings** | ADS-B Telemetry | Global | **24,286** | 0.73% | 11,160 | 731.14 km/h |
| **Asia-Pacific & Malaysia Airspace** | Commercial Aviation | Asia-Pacific | **159,697** | 4.83% | 8,047 | 635.29 km/h |

---

## 2. Live Calculated 5 V's Summary (2026-12-20)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{\text{total}}$) | **3,306,460 rows** (330.65% of 1M target) | $\sum N_i$ across all 8 collection day(s) |
| **1. Volume** | Today's Ingested Records ($N_{\text{today}}$) | **115,638 rows** | Collected on `2026-12-20` across 5 airspace regions |
| **1. Volume** | Observed Daily Average / 24h Run-Rate | **413,308** / **498,485 rec/day** | $N_{\text{total}} / D$ vs. $\lambda_{\text{sustained}} \times 24\text{h}$ |
| **1. Volume** | Projected Monthly Volume (30 Days) | **14,954,537 rows/month** | $\lambda_{\text{sustained}} \times 24\text{h} \times 30\text{d}$ |
| **1. Volume** | Projected Annual Volume (365 Days) | **181,946,864 rows/year** | $\lambda_{\text{sustained}} \times 24\text{h} \times 365\text{d}$ |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **139.984 MB** vs. **1521.605 MB** (10.87x smaller) | Columnar Snappy compression ($R_c = S_{\text{JSON}} / S_{\text{Parquet}}$) |
| **2. Velocity** | Sustained Collection Velocity | **20,770.19 rec/hr** (**5.7695 rec/s**) | $N_{\text{total}} / \Delta t_{\text{elapsed}}$ across continuous operation |
| **2. Velocity** | Active API Fetch Throughput ($\lambda_{\text{fetch}}$) | **5044.45 rec/s** (2377.13 KB/s) | $N_{\text{total}} / \Delta t_{\text{fetch}}$ during active HTTP downloads |
| **3. Variety** | Multi-Source Aviation & Weather Feeds | **5 airspaces + 172 METAR logs** | OpenSky ADS-B JSON + METAR JSON/Raw Text + Static Airports |
| **3. Variety** | Schema & Format Diversity | **22 attributes / 3 formats** | Nested JSON arrays $\rightarrow$ Snappy Parquet + METAR Text |
| **4. Veracity** | Cell Completeness ($C$) | **88.69%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **94.38%** (3,120,704 unique) | Deduplicated on `(icao24, last_contact)` |
| **4. Veracity** | Global Geospatial Validity ($V_{\text{geo}}$) | **99.27%** | Checks $-90^\circ \le \text{lat} \le 90^\circ$, $-180^\circ \le \text{lon} \le 180^\circ$ |
| **5. Value** | Active Aircraft Fleet Tracked | **100,442 aircraft** | Distinct ICAO24 transponders monitored globally |
| **5. Value** | Mean Aircraft Speed & Airborne Share | **559.98 km/h** (89.09% airborne) | Derived from live ADS-B ground velocity (`velocity`) |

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
| `2026-12-20` | 8 | **115,638** | **3,306,460** | 4,818.25 rec/hr | 1.3384 rec/s | 3,469,140 | 42,207,870 |

---

## 4. Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Global ADS-B Scale)
Polling live ADS-B aircraft state vectors across **North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace** accumulates **3,306,460 rows** so far at a sustained pace of **498,485 rows/day**, projecting to **14,954,537 rows/month** and **181,946,864 rows/year**. Storing decoded JSON state arrays in **Snappy-compressed Apache Parquet** achieves a **10.87x storage reduction** compared to row-oriented JSON.

### 2. Velocity (Continuous Stream Ingestion)
Upstream OpenSky ADS-B state vectors update every **10 seconds**. Automated polling every 30 minutes yields a sustained end-to-end collection velocity of **20,770.19 records/hour** (**5.7695 records/sec**), while active HTTP ingestion runs at **5044.45 records/sec**.

### 3. Variety (Nested ADS-B Arrays, METAR Weather Text & Airport Lookup)
The pipeline unifies **OpenSky nested JSON arrays**, **NOAA AviationWeather METAR JSON + raw meteorological text (`rawOb`)**, and **static airport coordinates** into columnar **Apache Parquet**, combining spatial coordinates, barometric/geometric altitude, kinematic vectors (`velocity`, `vertical_rate`), and callsign strings.

### 4. Veracity (Transponder Noise & Deduplication)
Real-world ADS-B receivers occasionally report unpositioned ground transponders (`latitude = null`) or repeated `last_contact` timestamps. Automated quality audits track **Completeness (88.69%)**, **Unique Transponder Updates (94.38%)**, and **Coordinate Validity (99.27%)** across every batch.

### 5. Value (Terminal Approach & Arrival Delay Prediction)
Monitoring **100,442 distinct aircraft** at a mean speed of **559.98 km/h** (89.09% airborne) enables airport ground operations to predict remaining flight approach time and arrival delays under changing METAR weather conditions.
