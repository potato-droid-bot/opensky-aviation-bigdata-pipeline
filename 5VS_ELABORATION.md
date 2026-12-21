# Big Data 5 V's Calculation & Elaboration Report (OpenSky Live Aviation + METAR)

**Last Automated Run (UTC):** `2026-12-21T12:37:23.848565+00:00`  
**Collected Data Subjects:** North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace  
**Official Open Data Sources:** [OpenSky Network REST API](https://openskynetwork.github.io/opensky-api/rest.html) & [NOAA AviationWeather METAR API](https://aviationweather.gov/data/api/)  
**License:** OpenSky Research/Non-Commercial Terms & NOAA Public Domain  

---

## 1. Collected Data Subjects Breakdown

| Data Subject | Transport Mode | Region | Collected Records | Share (%) | Distinct Aircraft | Mean Speed |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **North American Airspace** | Commercial Aviation | North America | **2,032,702** | 51.69% | 65,866 | 511.31 km/h |
| **European Airspace** | Commercial Aviation | Europe | **931,101** | 23.68% | 20,930 | 625.54 km/h |
| **Rest of World & Oceanic Airspace** | Commercial Aviation | Global | **741,196** | 18.85% | 31,467 | 606.94 km/h |
| **Unpositioned Transponder Pings** | ADS-B Telemetry | Global | **29,384** | 0.75% | 12,960 | 740.45 km/h |
| **Asia-Pacific & Malaysia Airspace** | Commercial Aviation | Asia-Pacific | **197,737** | 5.03% | 8,480 | 632.52 km/h |

---

## 2. Live Calculated 5 V's Summary (2026-12-21)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{\text{total}}$) | **3,932,120 rows** (393.21% of 1M target) | $\sum N_i$ across all 9 collection day(s) |
| **1. Volume** | Today's Ingested Records ($N_{\text{today}}$) | **164,816 rows** | Collected on `2026-12-21` across 5 airspace regions |
| **1. Volume** | Observed Daily Average / 24h Run-Rate | **436,902** / **495,812 rec/day** | $N_{\text{total}} / D$ vs. $\lambda_{\text{sustained}} \times 24\text{h}$ |
| **1. Volume** | Projected Monthly Volume (30 Days) | **14,874,365 rows/month** | $\lambda_{\text{sustained}} \times 24\text{h} \times 30\text{d}$ |
| **1. Volume** | Projected Annual Volume (365 Days) | **180,971,438 rows/year** | $\lambda_{\text{sustained}} \times 24\text{h} \times 365\text{d}$ |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **166.573 MB** vs. **1808.965 MB** (10.86x smaller) | Columnar Snappy compression ($R_c = S_{\text{JSON}} / S_{\text{Parquet}}$) |
| **2. Velocity** | Sustained Collection Velocity | **20,658.84 rec/hr** (**5.7386 rec/s**) | $N_{\text{total}} / \Delta t_{\text{elapsed}}$ across continuous operation |
| **2. Velocity** | Active API Fetch Throughput ($\lambda_{\text{fetch}}$) | **5027.17 rec/s** (2368.25 KB/s) | $N_{\text{total}} / \Delta t_{\text{fetch}}$ during active HTTP downloads |
| **3. Variety** | Multi-Source Aviation & Weather Feeds | **5 airspaces + 209 METAR logs** | OpenSky ADS-B JSON + METAR JSON/Raw Text + Static Airports |
| **3. Variety** | Schema & Format Diversity | **22 attributes / 3 formats** | Nested JSON arrays $\rightarrow$ Snappy Parquet + METAR Text |
| **4. Veracity** | Cell Completeness ($C$) | **88.7%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **94.42%** (3,712,645 unique) | Deduplicated on `(icao24, last_contact)` |
| **4. Veracity** | Global Geospatial Validity ($V_{\text{geo}}$) | **99.25%** | Checks $-90^\circ \le \text{lat} \le 90^\circ$, $-180^\circ \le \text{lon} \le 180^\circ$ |
| **5. Value** | Active Aircraft Fleet Tracked | **105,775 aircraft** | Distinct ICAO24 transponders monitored globally |
| **5. Value** | Mean Aircraft Speed & Airborne Share | **564.2 km/h** (89.09% airborne) | Derived from live ADS-B ground velocity (`velocity`) |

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
| `2026-12-21` | 12 | **164,816** | **3,932,120** | 6,867.33 rec/hr | 1.9076 rec/s | 4,944,480 | 60,157,840 |

---

## 4. Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Global ADS-B Scale)
Polling live ADS-B aircraft state vectors across **North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace** accumulates **3,932,120 rows** so far at a sustained pace of **495,812 rows/day**, projecting to **14,874,365 rows/month** and **180,971,438 rows/year**. Storing decoded JSON state arrays in **Snappy-compressed Apache Parquet** achieves a **10.86x storage reduction** compared to row-oriented JSON.

### 2. Velocity (Continuous Stream Ingestion)
Upstream OpenSky ADS-B state vectors update every **10 seconds**. Automated polling every 30 minutes yields a sustained end-to-end collection velocity of **20,658.84 records/hour** (**5.7386 records/sec**), while active HTTP ingestion runs at **5027.17 records/sec**.

### 3. Variety (Nested ADS-B Arrays, METAR Weather Text & Airport Lookup)
The pipeline unifies **OpenSky nested JSON arrays**, **NOAA AviationWeather METAR JSON + raw meteorological text (`rawOb`)**, and **static airport coordinates** into columnar **Apache Parquet**, combining spatial coordinates, barometric/geometric altitude, kinematic vectors (`velocity`, `vertical_rate`), and callsign strings.

### 4. Veracity (Transponder Noise & Deduplication)
Real-world ADS-B receivers occasionally report unpositioned ground transponders (`latitude = null`) or repeated `last_contact` timestamps. Automated quality audits track **Completeness (88.7%)**, **Unique Transponder Updates (94.42%)**, and **Coordinate Validity (99.25%)** across every batch.

### 5. Value (Terminal Approach & Arrival Delay Prediction)
Monitoring **105,775 distinct aircraft** at a mean speed of **564.2 km/h** (89.09% airborne) enables airport ground operations to predict remaining flight approach time and arrival delays under changing METAR weather conditions.
