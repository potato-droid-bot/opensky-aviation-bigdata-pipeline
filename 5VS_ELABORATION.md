# Big Data 5 V's Calculation & Elaboration Report (OpenSky Live Aviation + METAR)

**Last Automated Run (UTC):** `2026-12-14T21:30:52.980431+00:00`  
**Collected Data Subjects:** North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace  
**Official Open Data Sources:** [OpenSky Network REST API](https://openskynetwork.github.io/opensky-api/rest.html) & [NOAA AviationWeather METAR API](https://aviationweather.gov/data/api/)  
**License:** OpenSky Research/Non-Commercial Terms & NOAA Public Domain  

---

## 1. Collected Data Subjects Breakdown

| Data Subject | Transport Mode | Region | Collected Records | Share (%) | Distinct Aircraft | Mean Speed |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **North American Airspace** | Commercial Aviation | North America | **209,349** | 52.7% | 26,290 | 527.19 km/h |
| **European Airspace** | Commercial Aviation | Europe | **97,128** | 24.45% | 10,913 | 614.98 km/h |
| **Rest of World & Oceanic Airspace** | Commercial Aviation | Global | **70,801** | 17.82% | 13,923 | 606.38 km/h |
| **Unpositioned Transponder Pings** | ADS-B Telemetry | Global | **3,027** | 0.76% | 1,623 | 734.65 km/h |
| **Asia-Pacific & Malaysia Airspace** | Commercial Aviation | Asia-Pacific | **16,971** | 4.27% | 3,823 | 654.02 km/h |

---

## 2. Live Calculated 5 V's Summary (2026-12-14)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{\text{total}}$) | **397,276 rows** (39.73% of 1M target) | $\sum N_i$ across all 2 collection day(s) |
| **1. Volume** | Today's Ingested Records ($N_{\text{today}}$) | **203,801 rows** | Collected on `2026-12-14` across 5 airspace regions |
| **1. Volume** | Observed Daily Average / 24h Run-Rate | **198,638** / **305,329 rec/day** | $N_{\text{total}} / D$ vs. $\lambda_{\text{sustained}} \times 24\text{h}$ |
| **1. Volume** | Projected Monthly Volume (30 Days) | **9,159,862 rows/month** | $\lambda_{\text{sustained}} \times 24\text{h} \times 30\text{d}$ |
| **1. Volume** | Projected Annual Volume (365 Days) | **111,444,983 rows/year** | $\lambda_{\text{sustained}} \times 24\text{h} \times 365\text{d}$ |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **16.887 MB** vs. **182.787 MB** (10.82x smaller) | Columnar Snappy compression ($R_c = S_{\text{JSON}} / S_{\text{Parquet}}$) |
| **2. Velocity** | Sustained Collection Velocity | **12,722.03 rec/hr** (**3.5339 rec/s**) | $N_{\text{total}} / \Delta t_{\text{elapsed}}$ across continuous operation |
| **2. Velocity** | Active API Fetch Throughput ($\lambda_{\text{fetch}}$) | **4336.36 rec/s** (2043.04 KB/s) | $N_{\text{total}} / \Delta t_{\text{fetch}}$ during active HTTP downloads |
| **3. Variety** | Multi-Source Aviation & Weather Feeds | **5 airspaces + 21 METAR logs** | OpenSky ADS-B JSON + METAR JSON/Raw Text + Static Airports |
| **3. Variety** | Schema & Format Diversity | **22 attributes / 3 formats** | Nested JSON arrays $\rightarrow$ Snappy Parquet + METAR Text |
| **4. Veracity** | Cell Completeness ($C$) | **88.64%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **94.8%** (376,614 unique) | Deduplicated on `(icao24, last_contact)` |
| **4. Veracity** | Global Geospatial Validity ($V_{\text{geo}}$) | **99.24%** | Checks $-90^\circ \le \text{lat} \le 90^\circ$, $-180^\circ \le \text{lon} \le 180^\circ$ |
| **5. Value** | Active Aircraft Fleet Tracked | **47,627 aircraft** | Distinct ICAO24 transponders monitored globally |
| **5. Value** | Mean Aircraft Speed & Airborne Share | **569.76 km/h** (88.59% airborne) | Derived from live ADS-B ground velocity (`velocity`) |

---

## 3. Daily & Cumulative Collection Breakdown

| Date (UTC) | Batches | Daily Records | Cumulative Records | Daily Velocity (rec/hr) | Daily Velocity (rec/s) | Est. Monthly (30d) | Est. Yearly (365d) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2026-12-13` | 9 | **193,475** | **193,475** | 8,061.46 rec/hr | 2.2393 rec/s | 5,804,250 | 70,618,375 |
| `2026-12-14` | 12 | **203,801** | **397,276** | 8,491.71 rec/hr | 2.3588 rec/s | 6,114,030 | 74,387,365 |

---

## 4. Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Global ADS-B Scale)
Polling live ADS-B aircraft state vectors across **North American Airspace, European Airspace, Rest of World & Oceanic Airspace, Unpositioned Transponder Pings, Asia-Pacific & Malaysia Airspace** accumulates **397,276 rows** so far at a sustained pace of **305,329 rows/day**, projecting to **9,159,862 rows/month** and **111,444,983 rows/year**. Storing decoded JSON state arrays in **Snappy-compressed Apache Parquet** achieves a **10.82x storage reduction** compared to row-oriented JSON.

### 2. Velocity (Continuous Stream Ingestion)
Upstream OpenSky ADS-B state vectors update every **10 seconds**. Automated polling every 30 minutes yields a sustained end-to-end collection velocity of **12,722.03 records/hour** (**3.5339 records/sec**), while active HTTP ingestion runs at **4336.36 records/sec**.

### 3. Variety (Nested ADS-B Arrays, METAR Weather Text & Airport Lookup)
The pipeline unifies **OpenSky nested JSON arrays**, **NOAA AviationWeather METAR JSON + raw meteorological text (`rawOb`)**, and **static airport coordinates** into columnar **Apache Parquet**, combining spatial coordinates, barometric/geometric altitude, kinematic vectors (`velocity`, `vertical_rate`), and callsign strings.

### 4. Veracity (Transponder Noise & Deduplication)
Real-world ADS-B receivers occasionally report unpositioned ground transponders (`latitude = null`) or repeated `last_contact` timestamps. Automated quality audits track **Completeness (88.64%)**, **Unique Transponder Updates (94.8%)**, and **Coordinate Validity (99.24%)** across every batch.

### 5. Value (Terminal Approach & Arrival Delay Prediction)
Monitoring **47,627 distinct aircraft** at a mean speed of **569.76 km/h** (88.59% airborne) enables airport ground operations to predict remaining flight approach time and arrival delays under changing METAR weather conditions.
