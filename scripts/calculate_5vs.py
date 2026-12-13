import json
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

SUBJECT_MAP = {
    "asia_pacific_airspace": ("Asia-Pacific & Malaysia Airspace", "Commercial Aviation", "Asia-Pacific"),
    "europe_airspace": ("European Airspace", "Commercial Aviation", "Europe"),
    "north_america_airspace": ("North American Airspace", "Commercial Aviation", "North America"),
    "rest_of_world_airspace": ("Rest of World & Oceanic Airspace", "Commercial Aviation", "Global"),
    "global_unpositioned_aircraft": ("Unpositioned Transponder Pings", "ADS-B Telemetry", "Global"),
}


def main() -> None:
    now_utc = datetime.now(timezone.utc)
    date_str = now_utc.strftime("%Y-%m-%d")

    parquet_files = sorted(Path("data/processed").rglob("opensky_batch_*.parquet"))
    telemetry_files = sorted(Path("data/processed").rglob("_telemetry_*.json"))
    metar_files = sorted(Path("data/weather").rglob("metar_*.json"))

    if not parquet_files or not telemetry_files:
        raise FileNotFoundError("No OpenSky batch files found in data/processed/")

    tel_records = [json.loads(f.read_text(encoding="utf-8")) for f in telemetry_files]
    tel_df = pd.DataFrame(tel_records)
    df = pd.concat((pd.read_parquet(f) for f in parquet_files), ignore_index=True)

    df["data_subject"] = df["agency_feed"].map(
        lambda k: SUBJECT_MAP.get(k, (str(k), "Commercial Aviation", "Global"))[0]
    )

    # --- 1. COLLECTED DATA SUBJECTS BREAKDOWN ---
    total_records = int(len(df))
    subject_rows_md = []
    active_subjects = []

    for feed_key, sub_df in df.groupby("agency_feed", sort=False):
        subj_name, mode, region = SUBJECT_MAP.get(
            feed_key, (str(feed_key), "Commercial Aviation", "Global")
        )
        active_subjects.append(subj_name)
        cnt = int(len(sub_df))
        share_pct = round((cnt / max(total_records, 1)) * 100, 2)
        veh_cnt = int(sub_df["icao24"].nunique()) if "icao24" in sub_df.columns else 0

        if "velocity" in sub_df.columns:
            spds = pd.to_numeric(sub_df["velocity"], errors="coerce").dropna()
            avg_spd = round(float(spds.mean() * 3.6), 2) if len(spds) else 0.0
        else:
            avg_spd = 0.0

        subject_rows_md.append(
            f"| **{subj_name}** | {mode} | {region} | **{cnt:,}** | {share_pct}% | {veh_cnt:,} | {avg_spd} km/h |"
        )

    subject_table_md = "\n".join(subject_rows_md)
    subjects_banner = ", ".join(active_subjects)

    # --- DAILY & CUMULATIVE BREAKDOWN ---
    daily_grp = (
        tel_df.groupby("date", as_index=False)
        .agg(
            batches=("record_count", "count"),
            daily_records=("record_count", "sum"),
            daily_parquet_mb=("parquet_bytes", lambda s: round(s.sum() / (1024 ** 2), 3)),
            daily_fetch_sec=("total_fetch_duration_sec", "sum"),
        )
        .sort_values("date")
    )
    daily_grp["cumulative_records"] = daily_grp["daily_records"].cumsum()
    daily_grp["daily_rec_per_hr"] = (daily_grp["daily_records"] / 24.0).round(2)
    daily_grp["daily_rec_per_sec"] = (daily_grp["daily_records"] / 86400.0).round(4)
    daily_grp["est_monthly_30d"] = (daily_grp["daily_records"] * 30).astype(int)
    daily_grp["est_yearly_365d"] = (daily_grp["daily_records"] * 365).astype(int)

    # --- VOLUME, VELOCITY, VARIETY, VERACITY, VALUE ---
    today_records = int(tel_df[tel_df["date"] == date_str]["record_count"].sum())
    num_days = int(len(daily_grp))
    avg_daily_records = int(round(total_records / max(num_days, 1)))

    total_parquet_mb = round(tel_df["parquet_bytes"].sum() / (1024 ** 2), 3)
    total_json_equiv_mb = round(tel_df["json_equiv_bytes"].sum() / (1024 ** 2), 3)
    compression_ratio = round(
        tel_df["json_equiv_bytes"].sum() / max(tel_df["parquet_bytes"].sum(), 1), 2
    )
    tier_b_progress_pct = round((total_records / 1_000_000) * 100, 2)

    total_fetch_sec = max(float(tel_df["total_fetch_duration_sec"].sum()), 0.001)
    api_throughput_rec_sec = round(total_records / total_fetch_sec, 2)
    api_throughput_kb_sec = round(
        (tel_df["json_equiv_bytes"].sum() / 1024) / total_fetch_sec, 2
    )

    ts_col = pd.to_datetime(df["collected_at_utc"], errors="coerce").dropna()
    elapsed_sec = max((ts_col.max() - ts_col.min()).total_seconds(), 1800.0)
    elapsed_hr = elapsed_sec / 3600.0

    sustained_rec_per_sec = round(total_records / elapsed_sec, 4)
    sustained_rec_per_hr = round(total_records / elapsed_hr, 2)

    run_rate_daily_records = int(round(sustained_rec_per_hr * 24))
    projected_monthly_records = int(round(sustained_rec_per_hr * 24 * 30))
    projected_yearly_records = int(round(sustained_rec_per_hr * 24 * 365))

    distinct_regions = int(df["agency_feed"].nunique())
    total_attributes = int(len(df.columns))

    completeness_pct = round((int(df.count().sum()) / max(df.size, 1)) * 100, 2)
    unique_updates = len(df.drop_duplicates(subset=["icao24", "last_contact"]))
    uniqueness_pct = round((unique_updates / max(total_records, 1)) * 100, 2)

    lat = pd.to_numeric(df["latitude"], errors="coerce")
    lon = pd.to_numeric(df["longitude"], errors="coerce")
    valid_geo = df[(lat >= -90.0) & (lat <= 90.0) & (lon >= -180.0) & (lon <= 180.0)]
    geo_validity_pct = round((len(valid_geo) / max(total_records, 1)) * 100, 2)

    distinct_aircraft = int(df["icao24"].nunique())
    speeds_ms = pd.to_numeric(df["velocity"], errors="coerce").dropna()
    mean_speed_kmh = round(float(speeds_ms.mean() * 3.6), 2) if len(speeds_ms) else 0.0
    airborne_pct = round(((~df["on_ground"].fillna(False)).sum() / max(total_records, 1)) * 100, 2)

    metrics_dir = Path("metrics")
    metrics_dir.mkdir(parents=True, exist_ok=True)
    history_csv = metrics_dir / "5vs_history.csv"

    row = {
        "date": date_str,
        "cumulative_records": total_records,
        "today_records": today_records,
        "avg_daily_records": avg_daily_records,
        "run_rate_daily_records": run_rate_daily_records,
        "projected_monthly_30d": projected_monthly_records,
        "projected_yearly_365d": projected_yearly_records,
        "tier_b_1m_progress_pct": tier_b_progress_pct,
        "cumulative_parquet_mb": total_parquet_mb,
        "json_equiv_mb": total_json_equiv_mb,
        "compression_ratio": compression_ratio,
        "api_throughput_rec_sec": api_throughput_rec_sec,
        "sustained_rec_per_sec": sustained_rec_per_sec,
        "sustained_rec_per_hr": sustained_rec_per_hr,
        "distinct_regions": distinct_regions,
        "metar_files_logged": len(metar_files),
        "total_attributes": total_attributes,
        "completeness_pct": completeness_pct,
        "uniqueness_pct": uniqueness_pct,
        "geo_validity_pct": geo_validity_pct,
        "distinct_aircraft": distinct_aircraft,
        "mean_fleet_speed_kmh": mean_speed_kmh,
        "airborne_pct": airborne_pct,
    }

    if history_csv.exists():
        hist_df = pd.read_csv(history_csv)
        hist_df = hist_df[hist_df["date"] != date_str]
        hist_df = pd.concat([hist_df, pd.DataFrame([row])], ignore_index=True)
    else:
        hist_df = pd.DataFrame([row])

    hist_df.to_csv(history_csv, index=False)

    preview_cols = ["data_subject"] + [c for c in df.columns if c != "data_subject"]
    df[preview_cols].head(30).to_csv(metrics_dir / "sample_preview.csv", index=False)

    daily_rows_md = []
    for _, r in daily_grp.iterrows():
        daily_rows_md.append(
            f"| `{r['date']}` | {int(r['batches'])} | **{int(r['daily_records']):,}** | "
            f"**{int(r['cumulative_records']):,}** | {r['daily_rec_per_hr']:,.2f} rec/hr | "
            f"{r['daily_rec_per_sec']:.4f} rec/s | {int(r['est_monthly_30d']):,} | {int(r['est_yearly_365d']):,} |"
        )
    daily_table_md = "\n".join(daily_rows_md)

    report = f"""# Big Data 5 V's Calculation & Elaboration Report (OpenSky Live Aviation + METAR)

**Last Automated Run (UTC):** `{now_utc.isoformat()}`  
**Collected Data Subjects:** {subjects_banner}  
**Official Open Data Sources:** [OpenSky Network REST API](https://openskynetwork.github.io/opensky-api/rest.html) & [NOAA AviationWeather METAR API](https://aviationweather.gov/data/api/)  
**License:** OpenSky Research/Non-Commercial Terms & NOAA Public Domain  

---

## 1. Collected Data Subjects Breakdown

| Data Subject | Transport Mode | Region | Collected Records | Share (%) | Distinct Aircraft | Mean Speed |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
{subject_table_md}

---

## 2. Live Calculated 5 V's Summary ({date_str})

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{{\\text{{total}}}}$) | **{total_records:,} rows** ({tier_b_progress_pct}% of 1M target) | $\\sum N_i$ across all {num_days} collection day(s) |
| **1. Volume** | Today's Ingested Records ($N_{{\\text{{today}}}}$) | **{today_records:,} rows** | Collected on `{date_str}` across {distinct_regions} airspace regions |
| **1. Volume** | Observed Daily Average / 24h Run-Rate | **{avg_daily_records:,}** / **{run_rate_daily_records:,} rec/day** | $N_{{\\text{{total}}}} / D$ vs. $\\lambda_{{\\text{{sustained}}}} \\times 24\\text{{h}}$ |
| **1. Volume** | Projected Monthly Volume (30 Days) | **{projected_monthly_records:,} rows/month** | $\\lambda_{{\\text{{sustained}}}} \\times 24\\text{{h}} \\times 30\\text{{d}}$ |
| **1. Volume** | Projected Annual Volume (365 Days) | **{projected_yearly_records:,} rows/year** | $\\lambda_{{\\text{{sustained}}}} \\times 24\\text{{h}} \\times 365\\text{{d}}$ |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **{total_parquet_mb} MB** vs. **{total_json_equiv_mb} MB** ({compression_ratio}x smaller) | Columnar Snappy compression ($R_c = S_{{\\text{{JSON}}}} / S_{{\\text{{Parquet}}}}$) |
| **2. Velocity** | Sustained Collection Velocity | **{sustained_rec_per_hr:,} rec/hr** (**{sustained_rec_per_sec} rec/s**) | $N_{{\\text{{total}}}} / \\Delta t_{{\\text{{elapsed}}}}$ across continuous operation |
| **2. Velocity** | Active API Fetch Throughput ($\\lambda_{{\\text{{fetch}}}}$) | **{api_throughput_rec_sec} rec/s** ({api_throughput_kb_sec} KB/s) | $N_{{\\text{{total}}}} / \\Delta t_{{\\text{{fetch}}}}$ during active HTTP downloads |
| **3. Variety** | Multi-Source Aviation & Weather Feeds | **{distinct_regions} airspaces + {len(metar_files)} METAR logs** | OpenSky ADS-B JSON + METAR JSON/Raw Text + Static Airports |
| **3. Variety** | Schema & Format Diversity | **{total_attributes} attributes / 3 formats** | Nested JSON arrays $\\rightarrow$ Snappy Parquet + METAR Text |
| **4. Veracity** | Cell Completeness ($C$) | **{completeness_pct}%** | $C = (1 - N_{{\\text{{null}}}} / N_{{\\text{{cells}}}}) \\times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **{uniqueness_pct}%** ({unique_updates:,} unique) | Deduplicated on `(icao24, last_contact)` |
| **4. Veracity** | Global Geospatial Validity ($V_{{\\text{{geo}}}}$) | **{geo_validity_pct}%** | Checks $-90^\\circ \\le \\text{{lat}} \\le 90^\\circ$, $-180^\\circ \\le \\text{{lon}} \\le 180^\\circ$ |
| **5. Value** | Active Aircraft Fleet Tracked | **{distinct_aircraft:,} aircraft** | Distinct ICAO24 transponders monitored globally |
| **5. Value** | Mean Aircraft Speed & Airborne Share | **{mean_speed_kmh} km/h** ({airborne_pct}% airborne) | Derived from live ADS-B ground velocity (`velocity`) |

---

## 3. Daily & Cumulative Collection Breakdown

| Date (UTC) | Batches | Daily Records | Cumulative Records | Daily Velocity (rec/hr) | Daily Velocity (rec/s) | Est. Monthly (30d) | Est. Yearly (365d) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
{daily_table_md}

---

## 4. Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Global ADS-B Scale)
Polling live ADS-B aircraft state vectors across **{subjects_banner}** accumulates **{total_records:,} rows** so far at a sustained pace of **{run_rate_daily_records:,} rows/day**, projecting to **{projected_monthly_records:,} rows/month** and **{projected_yearly_records:,} rows/year**. Storing decoded JSON state arrays in **Snappy-compressed Apache Parquet** achieves a **{compression_ratio}x storage reduction** compared to row-oriented JSON.

### 2. Velocity (Continuous Stream Ingestion)
Upstream OpenSky ADS-B state vectors update every **10 seconds**. Automated polling every 30 minutes yields a sustained end-to-end collection velocity of **{sustained_rec_per_hr:,} records/hour** (**{sustained_rec_per_sec} records/sec**), while active HTTP ingestion runs at **{api_throughput_rec_sec} records/sec**.

### 3. Variety (Nested ADS-B Arrays, METAR Weather Text & Airport Lookup)
The pipeline unifies **OpenSky nested JSON arrays**, **NOAA AviationWeather METAR JSON + raw meteorological text (`rawOb`)**, and **static airport coordinates** into columnar **Apache Parquet**, combining spatial coordinates, barometric/geometric altitude, kinematic vectors (`velocity`, `vertical_rate`), and callsign strings.

### 4. Veracity (Transponder Noise & Deduplication)
Real-world ADS-B receivers occasionally report unpositioned ground transponders (`latitude = null`) or repeated `last_contact` timestamps. Automated quality audits track **Completeness ({completeness_pct}%)**, **Unique Transponder Updates ({uniqueness_pct}%)**, and **Coordinate Validity ({geo_validity_pct}%)** across every batch.

### 5. Value (Terminal Approach & Arrival Delay Prediction)
Monitoring **{distinct_aircraft:,} distinct aircraft** at a mean speed of **{mean_speed_kmh} km/h** ({airborne_pct}% airborne) enables airport ground operations to predict remaining flight approach time and arrival delays under changing METAR weather conditions.
"""
    Path("5VS_ELABORATION.md").write_text(report, encoding="utf-8")
    print(f"[{date_str}] Updated 5VS_ELABORATION.md | Cumulative records: {total_records:,}")


if __name__ == "__main__":
    main()
