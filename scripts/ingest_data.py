import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
import requests

OPENSKY_STATES_URL = "https://opensky-network.org/api/states/all"
OPENSKY_TOKEN_URL = (
    "https://auth.opensky-network.org/auth/realms/opensky-network/protocol/openid-connect/token"
)
METAR_API_URL = (
    "https://aviationweather.gov/api/data/metar"
    "?ids=WMKK,WMKP,WSSS,VTBS,WIII,RPLL,VHHH,WBKK,OMDB,EGLL,KJFK,RJTT&format=json"
)

# 2 global snapshots spaced 30s apart per 30-min workflow run (~96 calls/day)
POLL_CYCLES = 2
REQUEST_SPACING_SEC = 30

STATE_COLUMNS = [
    "icao24",
    "callsign",
    "origin_country",
    "time_position",
    "last_contact",
    "longitude",
    "latitude",
    "baro_altitude",
    "on_ground",
    "velocity",
    "true_track",
    "vertical_rate",
    "sensors",
    "geo_altitude",
    "squawk",
    "spi",
    "position_source",
    "category",
]


def get_opensky_headers() -> dict:
    headers = {"User-Agent": "USM-EEM426-BigData-TierB/1.0"}
    client_id = os.getenv("OPENSKY_CLIENT_ID", "").strip()
    client_secret = os.getenv("OPENSKY_CLIENT_SECRET", "").strip()
    if client_id and client_secret:
        token_resp = requests.post(
            OPENSKY_TOKEN_URL,
            data={
                "grant_type": "client_credentials",
                "client_id": client_id,
                "client_secret": client_secret,
            },
            timeout=20,
        )
        if token_resp.ok:
            token = token_resp.json().get("access_token")
            if token:
                headers["Authorization"] = f"Bearer {token}"
    return headers


def classify_airspace_subject(lat: float | None, lon: float | None) -> str:
    if lat is None or lon is None:
        return "global_unpositioned_aircraft"
    if -11.0 <= lat <= 28.0 and 92.0 <= lon <= 141.0:
        return "asia_pacific_airspace"
    if 24.0 <= lat <= 55.0 and -130.0 <= lon <= -60.0:
        return "north_america_airspace"
    if 35.0 <= lat <= 70.0 and -15.0 <= lon <= 45.0:
        return "europe_airspace"
    return "rest_of_world_airspace"


def fetch_opensky_states(headers: dict, collected_utc: str) -> tuple[list[dict], float]:
    for attempt in range(3):
        t0 = time.perf_counter()
        resp = requests.get(OPENSKY_STATES_URL, headers=headers, timeout=35)
        elapsed = time.perf_counter() - t0

        if resp.status_code == 429 and attempt < 2:
            retry_after = int(resp.headers.get("X-Rate-Limit-Retry-After-Seconds", "60"))
            time.sleep(min(retry_after, 90))
            continue

        resp.raise_for_status()
        payload = resp.json()
        snapshot_ts = payload.get("time")
        states = payload.get("states") or []

        rows = []
        for st in states:
            rec = {
                STATE_COLUMNS[i]: (st[i] if i < len(st) else None)
                for i in range(len(STATE_COLUMNS))
            }
            if isinstance(rec.get("callsign"), str):
                rec["callsign"] = rec["callsign"].strip() or None
            if isinstance(rec.get("sensors"), list):
                rec["sensors"] = ",".join(str(x) for x in rec["sensors"])

            rec["agency_feed"] = classify_airspace_subject(
                rec.get("latitude"), rec.get("longitude")
            )
            rec["snapshot_ts"] = snapshot_ts
            rec["collected_at_utc"] = collected_utc
            rows.append(rec)

        return rows, elapsed

    return [], 0.0


def fetch_metar_weather(collected_utc: str) -> tuple[list[dict], float]:
    t0 = time.perf_counter()
    resp = requests.get(
        METAR_API_URL, headers={"User-Agent": "USM-EEM426-BigData-TierB/1.0"}, timeout=25
    )
    elapsed = time.perf_counter() - t0
    if resp.status_code != 200:
        return [], elapsed
    items = resp.json() if isinstance(resp.json(), list) else []
    for item in items:
        item["collected_at_utc"] = collected_utc
    return items, elapsed


def main() -> None:
    run_start = datetime.now(timezone.utc)
    date_str = run_start.strftime("%Y-%m-%d")
    time_tag = run_start.strftime("%H%M%S")

    proc_dir = Path("data/processed") / date_str
    weather_dir = Path("data/weather") / date_str
    proc_dir.mkdir(parents=True, exist_ok=True)
    weather_dir.mkdir(parents=True, exist_ok=True)

    headers = get_opensky_headers()
    all_records: list[dict] = []
    metar_records: list[dict] = []
    total_fetch_sec = 0.0
    successful_calls = 0

    for cycle in range(1, POLL_CYCLES + 1):
        cycle_utc = datetime.now(timezone.utc).isoformat()
        try:
            rows, elapsed_sec = fetch_opensky_states(headers, cycle_utc)
            all_records.extend(rows)
            total_fetch_sec += elapsed_sec
            successful_calls += 1
        except requests.RequestException as exc:
            print(f"[Cycle {cycle}] OpenSky warning: {exc}")

        if cycle == 1:
            try:
                w_rows, w_elapsed = fetch_metar_weather(cycle_utc)
                metar_records.extend(w_rows)
                total_fetch_sec += w_elapsed
            except requests.RequestException as exc:
                print(f"[Cycle {cycle}] METAR warning: {exc}")

        if cycle < POLL_CYCLES:
            time.sleep(REQUEST_SPACING_SEC)

    if not all_records:
        raise RuntimeError("No OpenSky ADS-B records collected in this window.")

    df = pd.DataFrame(all_records)
    parquet_path = proc_dir / f"opensky_batch_{time_tag}.parquet"
    df.to_parquet(parquet_path, index=False, compression="snappy")

    if metar_records:
        metar_path = weather_dir / f"metar_{time_tag}.json"
        metar_path.write_text(json.dumps(metar_records, indent=2), encoding="utf-8")

    json_equiv_bytes = len(df.to_json(orient="records", lines=True).encode("utf-8"))

    telemetry = {
        "provenance": {
            "dataset": "OpenSky Network Live ADS-B State Vectors + AviationWeather METAR",
            "endpoints": {
                "opensky_states": OPENSKY_STATES_URL,
                "aviation_weather_metar": METAR_API_URL,
            },
            "license": "OpenSky Research/Non-Commercial Terms & NOAA Public Domain",
        },
        "date": date_str,
        "run_started_utc": run_start.isoformat(),
        "run_finished_utc": datetime.now(timezone.utc).isoformat(),
        "poll_cycles": POLL_CYCLES,
        "successful_api_calls": successful_calls,
        "record_count": len(df),
        "metar_station_count": len(metar_records),
        "column_count": len(df.columns),
        "total_fetch_duration_sec": round(total_fetch_sec, 4),
        "json_equiv_bytes": json_equiv_bytes,
        "parquet_bytes": parquet_path.stat().st_size,
    }

    telemetry_path = proc_dir / f"_telemetry_{time_tag}.json"
    telemetry_path.write_text(json.dumps(telemetry, indent=2), encoding="utf-8")
    print(f"[{date_str} {time_tag}] Saved {len(df):,} OpenSky ADS-B rows to {parquet_path}")


if __name__ == "__main__":
    main()
