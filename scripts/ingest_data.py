import argparse
import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import requests

TOKEN_URL = (
    "https://auth.opensky-network.org/auth/realms/opensky-network"
    "/protocol/openid-connect/token"
)
STATES_URL = "https://opensky-network.org/api/states/all"
ARRIVALS_URL = "https://opensky-network.org/api/flights/arrival"
METAR_URL = "https://aviationweather.gov/api/data/metar"

# 4.90° x 4.90° = 24.01 sq° (strictly <= 25 sq° -> 1 credit/call)
HUB_COORDS = {
    "KJFK": (40.6413, -73.7781),
    "EGLL": (51.4700, -0.4543),
    "WMKK": (2.7456, 101.7099),
    "WSSS": (1.3644, 103.9915),
    "RJTT": (35.5494, 139.7798),
}

# Default: 2 hubs @ 60s, 50 min/hr = 2,400 credits/day.
# To monitor 5 hubs instead, put all 5 ICAOs here and pass --interval-sec 120.
ACTIVE_HUBS = ["KJFK", "EGLL"]
HALF_BOX_DEG = 2.45

STATE_COLS = [
    "icao24", "callsign", "origin_country", "time_position", "last_contact",
    "longitude", "latitude", "baro_altitude", "on_ground", "velocity",
    "true_track", "vertical_rate", "geo_altitude", "squawk", "spi",
    "position_source", "category", "hub_box", "snapshot_ts", "collected_at_utc",
]


def make_bbox(lat: float, lon: float, half_deg: float = HALF_BOX_DEG) -> dict:
    return {
        "lamin": round(max(-90.0, lat - half_deg), 4),
        "lamax": round(min(90.0, lat + half_deg), 4),
        "lomin": round(max(-180.0, lon - half_deg), 4),
        "lomax": round(min(180.0, lon + half_deg), 4),
    }


def safe_int(val):
    return int(float(val)) if val is not None else None


def safe_float(val):
    return float(val) if val is not None else None


class OpenSkyAuth:
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self._token = None
        self._expires_at = 0.0

    def get_headers(self, force_refresh: bool = False) -> dict:
        if force_refresh or not self._token or time.time() >= self._expires_at - 120:
            resp = requests.post(
                TOKEN_URL,
                data={
                    "grant_type": "client_credentials",
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                },
                timeout=20,
            )
            resp.raise_for_status()
            payload = resp.json()
            self._token = payload["access_token"]
            self._expires_at = time.time() + int(payload.get("expires_in", 1800))
        return {"Authorization": f"Bearer {self._token}"}


def api_get(auth: OpenSkyAuth, url: str, params: dict) -> requests.Response:
    resp = requests.get(url, params=params, headers=auth.get_headers(), timeout=25)
    if resp.status_code == 401:
        resp = requests.get(
            url, params=params, headers=auth.get_headers(force_refresh=True), timeout=25
        )
    if resp.status_code == 429:
        retry_after = int(resp.headers.get("X-Rate-Limit-Retry-After-Seconds", "60"))
        print(f"[429] Rate-limited; sleeping {min(retry_after, 120)}s")
        time.sleep(min(retry_after, 120))
        resp = requests.get(url, params=params, headers=auth.get_headers(), timeout=25)
    return resp


def fetch_metar(hubs: list[str], run_dt: datetime) -> None:
    out_dir = Path("data/weather") / run_dt.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    resp = requests.get(
        METAR_URL,
        params={"ids": ",".join(hubs), "format": "json"},
        timeout=20,
    )
    resp.raise_for_status()
    if resp.status_code == 204 or not resp.text.strip():
        print("[INFO] METAR endpoint returned empty body.")
        return
    items = resp.json()
    utc_str = run_dt.isoformat()
    if isinstance(items, list):
        for rec in items:
            if isinstance(rec, dict):
                rec["collected_at_utc"] = utc_str
    out_file = out_dir / f"metar_{run_dt.strftime('%H%M%S')}.json"
    out_file.write_text(json.dumps(items), encoding="utf-8")
    count = len(items) if isinstance(items, list) else 1
    print(f"Saved METAR ({count} stations) -> {out_file}")


def run_states(auth: OpenSkyAuth, hubs: list[str], interval_sec: int, duration_min: int) -> None:
    run_dt = datetime.now(timezone.utc)
    try:
        fetch_metar(hubs, run_dt)
    except Exception as exc:
        print(f"[WARN] METAR fetch failed: {exc}")

    rows = []
    poll_count = 0
    last_remaining = None
    deadline = time.time() + max(0, duration_min * 60 - 15)

    while True:
        loop_start = time.time()
        now_iso = datetime.now(timezone.utc).isoformat()
        poll_count += 1

        for hub in hubs:
            lat, lon = HUB_COORDS[hub]
            params = {**make_bbox(lat, lon), "extended": 1}
            try:
                resp = api_get(auth, STATES_URL, params)
                last_remaining = resp.headers.get("X-Rate-Limit-Remaining", last_remaining)
                if resp.status_code != 200:
                    print(f"[WARN] {hub} HTTP {resp.status_code}: {resp.text[:200]}")
                    continue
                payload = resp.json()
                snap_ts = safe_int(payload.get("time"))
                for s in payload.get("states") or []:
                    s = list(s) + [None] * max(0, 18 - len(s))
                    rows.append({
                        "icao24": str(s[0]).strip().lower() if s[0] else None,
                        "callsign": str(s[1]).strip() if s[1] else None,
                        "origin_country": s[2],
                        "time_position": safe_float(s[3]),
                        "last_contact": safe_int(s[4]),
                        "longitude": safe_float(s[5]),
                        "latitude": safe_float(s[6]),
                        "baro_altitude": safe_float(s[7]),
                        "on_ground": bool(s[8]) if s[8] is not None else None,
                        "velocity": safe_float(s[9]),
                        "true_track": safe_float(s[10]),
                        "vertical_rate": safe_float(s[11]),
                        # s[12] (sensors) omitted to avoid Parquet list/int type conflicts
                        "geo_altitude": safe_float(s[13]),
                        "squawk": str(s[14]) if s[14] is not None else None,
                        "spi": bool(s[15]) if s[15] is not None else None,
                        "position_source": safe_int(s[16]),
                        "category": safe_int(s[17]),
                        "hub_box": hub,
                        "snapshot_ts": snap_ts,
                        "collected_at_utc": now_iso,
                    })
            except Exception as exc:
                print(f"[WARN] {hub} poll error: {exc}")

        if duration_min <= 0 or time.time() + interval_sec > deadline:
            break
        sleep_s = max(1.0, interval_sec - (time.time() - loop_start))
        time.sleep(sleep_s)

    if not rows:
        print("[ERROR] Zero state rows collected; skipping Parquet write.")
        return

    out_dir = Path("data/processed") / run_dt.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = run_dt.strftime("%H%M%S")
    pq_path = out_dir / f"opensky_{stamp}.parquet"
    df = pd.DataFrame(rows, columns=STATE_COLS)
    df.to_parquet(pq_path, compression="snappy", index=False)

    meta = {
        "mode": "states",
        "hubs": hubs,
        "box_sq_deg": round((2 * HALF_BOX_DEG) ** 2, 2),
        "interval_sec": interval_sec,
        "polls": poll_count,
        "rows": len(df),
        "rate_limit_remaining": last_remaining,
        "saved_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    (out_dir / f"_telemetry_{stamp}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"Saved {len(df):,} rows ({poll_count} polls, rem={last_remaining}) -> {pq_path}")


def run_arrivals(auth: OpenSkyAuth, hubs: list[str], days_ago: int = 1) -> None:
    target_day = (datetime.now(timezone.utc) - timedelta(days=days_ago)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    begin_ts = int(target_day.timestamp())
    end_ts = begin_ts + 86399  # full 24h UTC window (OpenSky max <= 2 days)
    out_dir = Path("data/arrivals") / target_day.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)

    for hub in hubs:
        resp = api_get(auth, ARRIVALS_URL, {"airport": hub, "begin": begin_ts, "end": end_ts})
        if resp.status_code == 404:
            print(f"[INFO] {hub}: no arrivals returned for {target_day.date()} (404)")
            continue
        if resp.status_code != 200:
            print(f"[WARN] {hub} arrivals HTTP {resp.status_code}: {resp.text[:200]}")
            continue
        items = resp.json() or []
        clean = [
            {
                "icao24": str(r.get("icao24", "")).strip().lower(),
                "callsign": str(r.get("callsign") or "").strip() or None,
                "firstSeen": safe_int(r.get("firstSeen")),
                "lastSeen": safe_int(r.get("lastSeen")),
                "estDepartureAirport": r.get("estDepartureAirport"),
                "estArrivalAirport": str(r.get("estArrivalAirport") or hub).strip().upper(),
                "queried_hub": hub,
            }
            for r in items
            if r.get("icao24") and r.get("lastSeen") is not None
        ]
        if clean:
            out_path = out_dir / f"arrivals_{hub}.parquet"
            pd.DataFrame(clean).to_parquet(out_path, compression="snappy", index=False)
            print(f"Saved {len(clean):,} arrivals -> {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["states", "arrivals"], default="states")
    parser.add_argument("--hubs", nargs="+", default=ACTIVE_HUBS)
    parser.add_argument("--interval-sec", type=int, default=60)
    parser.add_argument("--duration-min", type=int, default=50)
    parser.add_argument("--days-ago", type=int, default=1)
    args = parser.parse_args()

    cid = os.environ["OPENSKY_CLIENT_ID"].strip()
    csec = os.environ["OPENSKY_CLIENT_SECRET"].strip()
    auth = OpenSkyAuth(cid, csec)

    if args.mode == "states":
        run_states(auth, args.hubs, args.interval_sec, args.duration_min)
    else:
        run_arrivals(auth, args.hubs, args.days_ago)
