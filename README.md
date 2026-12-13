# Automated OpenSky Live Aviation & METAR Big Data Ingestion Pipeline

An automated data engineering pipeline built with Python and GitHub Actions that collects real-time global aircraft ADS-B state vectors from the OpenSky Network alongside live NOAA AviationWeather METAR airport observations, stores batches in Snappy-compressed Apache Parquet, and continuously calculates Big Data **5 V's (Volume, Velocity, Variety, Veracity, Value)** metrics.

## Official Data Sources & Attribution

* **OpenSky Network REST API:** `https://opensky-network.org/api/states/all` ([Documentation](https://openskynetwork.github.io/opensky-api/rest.html))
* **NOAA AviationWeather METAR API:** `https://aviationweather.gov/api/data/metar` ([Documentation](https://aviationweather.gov/data/api/))
* **Terms & License:** OpenSky Research/Non-Commercial Terms of Use & NOAA Public Domain

## Output Artifacts

* `data/processed/YYYY-MM-DD/opensky_batch_*.parquet` — Decoded ADS-B aircraft state vectors in Snappy-compressed Apache Parquet format.
* `data/weather/YYYY-MM-DD/metar_*.json` — Hourly airport METAR weather observations (structured JSON + raw meteorological text `rawOb`).
* `data/processed/YYYY-MM-DD/_telemetry_*.json` — Run provenance, API latency, and compression statistics per batch.
* `metrics/5vs_history.csv` — Longitudinal daily log of cumulative 5 V's metrics and progress toward the 1,000,000-record Tier B target.
* `metrics/sample_preview.csv` — Browser-readable 30-row sample table for inspecting decoded aircraft fields.
* `5VS_ELABORATION.md` — Auto-generated 5 V's calculation report and academic elaboration.
