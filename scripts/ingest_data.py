import argparse
import csv
import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import requests

REPORT_MD = "5VS_ELABORATION.md"
HISTORY_CSV = "metrics/5vs_history.csv"
PREVIEW_CSV = "sample_preview.csv"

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

HUB_NAMES = {
    "KJFK": "John F. Kennedy International Airport (New York, USA)",
    "EGLL": "London Heathrow Airport (London, UK)",
    "WMKK": "Kuala Lumpur International Airport (Sepang, Malaysia)",
    "WSSS": "Singapore Changi Airport (Singapore)",
    "RJTT": "Tokyo Haneda Airport (Tokyo, Japan)",
}

# Default: 2 hubs @ 60s, 50 min/hr = 2,400 credits/day.
ACTIVE_HUBS = ["KJFK", "EGLL"]
HALF_BOX_DEG = 2.45

STATE_SCHEMA = pa.schema([
    ("icao24", pa.string()),
    ("callsign", pa.string()),
    ("origin_country", pa.string()),
    ("time_position", pa.float64()),
    ("last_contact", pa.int64()),
    ("longitude", pa.float64()),
    ("latitude", pa.float64()),
    ("baro_altitude", pa.float64()),
    ("on_ground", pa.bool_()),
    ("velocity", pa.float64()),
    ("true_track", pa.float64()),
    ("vertical_rate", pa.float64()),
    # s[12] (sensors) omitted to avoid Parquet list/int type conflicts
    ("geo_altitude", pa.float64()),
    ("squawk", pa.string()),
    ("spi", pa.bool_()),
    ("position_source", pa.int64()),
    ("category", pa.int64()),
    ("hub_box", pa.string()),
    ("snapshot_ts", pa.int64()),
    ("collected_at_utc", pa.string()),
])

ARRIVALS_SCHEMA = pa.schema([
    ("icao24", pa.string()),
    ("callsign", pa.string()),
    ("firstSeen", pa.int64()),
    ("lastSeen", pa.int64()),
    ("estDepartureAirport", pa.string()),
    ("estArrivalAirport", pa.string()),
    ("queried_hub", pa.string()),
])


def make_bbox(lat: float, lon: float, half_deg: float = HALF_BOX_DEG) -> dict:
    return {
        "lamin": round(max(-90.0, lat - half_deg), 4),
        "lamax": round(min(90.0, lat + half_deg), 4),
        "lomin": round(max(-180.0, lon - half_deg), 4),
        "lomax": round(min(180.0, lon + half_deg), 4),
    }


def fmt_coord(val: float, pos: str, neg: str) -> str:
    return f"{abs(val):.2f}°{pos if val >= 0 else neg}"


def fmt_bbox(bb: dict) -> str:
    lat_s = f"{fmt_coord(bb['lamin'], 'N', 'S')} – {fmt_coord(bb['lamax'], 'N', 'S')}"
    lon_s = f"{fmt_coord(bb['lomin'], 'E', 'W')} – {fmt_coord(bb['lomax'], 'E', 'W')}"
    return f"`{lat_s}`, `{lon_s}`"


def fmt_int(val) -> str:
    try:
        return f"{int(float(val)):,}"
    except (TypeError, ValueError):
        return "0"


def safe_int(val):
    try:
        return int(float(val)) if val is not None else None
    except (TypeError, ValueError):
        return None


def safe_float(val):
    try:
        return float(val) if val is not None else None
    except (TypeError, ValueError):
        return None


class OpenSkyAuth:
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self._token = None
        self._expires_at = 0.0

    def get_headers(self, force_refresh: bool = False) -> dict:
        if force_refresh or not self._token or time.time() >= self._expires_at - 120:
            if not self.client_id or not self.client_secret:
                raise RuntimeError(
                    "OPENSKY_CLIENT_ID or OPENSKY_CLIENT_SECRET is empty in GitHub Secrets."
                )
            last_exc = None
            for attempt in range(1, 4):
                try:
                    resp = requests.post(
                        TOKEN_URL,
                        data={
                            "grant_type": "client_credentials",
                            "client_id": self.client_id,
                            "client_secret": self.client_secret,
                        },
                        timeout=20,
                    )
                except requests.RequestException as exc:
                    last_exc = exc
                    if attempt < 3:
                        time.sleep(attempt * 3)
                    continue

                if resp.status_code != 200:
                    msg = f"Token HTTP {resp.status_code}: {resp.text[:300]}"
                    if resp.status_code in (400, 401, 403):
                        raise RuntimeError(msg)
                    last_exc = RuntimeError(msg)
                    if attempt < 3:
                        time.sleep(attempt * 3)
                    continue

                payload = resp.json()
                token = payload.get("access_token")
                if not token:
                    raise RuntimeError(
                        f"Token response missing access_token: {str(payload)[:300]}"
                    )
                self._token = token
                self._expires_at = time.time() + int(payload.get("expires_in", 1800))
                break
            else:
                raise RuntimeError(
                    f"OAuth2 token request failed after 3 attempts: {last_exc}"
                )
        return {"Authorization": f"Bearer {self._token}"}


def api_get(
    auth: OpenSkyAuth,
    url: str,
    params: dict,
    deadline: float | None = None,
) -> tuple[requests.Response, float]:
    t0 = time.monotonic()
    resp = requests.get(url, params=params, headers=auth.get_headers(), timeout=25)
    if resp.status_code == 401:
        t0 = time.monotonic()
        resp = requests.get(
            url, params=params, headers=auth.get_headers(force_refresh=True), timeout=25
        )
    if resp.status_code == 429:
        retry_after = int(resp.headers.get("X-Rate-Limit-Retry-After-Seconds", "60"))
        max_wait = 120 if deadline is None else max(0, int(deadline - time.time()))
        wait_s = min(retry_after, max_wait)
        if wait_s > 0:
            print(f"[429] Rate-limited; sleeping {wait_s}s")
            time.sleep(wait_s)
            t0 = time.monotonic()
            resp = requests.get(url, params=params, headers=auth.get_headers(), timeout=25)
    latency_ms = (time.monotonic() - t0) * 1000.0
    return resp, latency_ms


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


def update_live_5vs(active_hubs: list[str], interval_sec: int) -> None:
    now_utc = datetime.now(timezone.utc)
    today_str = now_utc.strftime("%Y-%m-%d")

    hub_files = []
    hub_dates = set()
    hub_rows = 0
    hub_today_rows = 0
    hub_parquet_bytes = 0
    hub_json_bytes = 0
    hub_polls = 0
    hub_row_counts = {h: 0 for h in active_hubs}
    latencies_ms = []
    min_snap_ts = None
    max_snap_ts = None
    last_rem = None
    latest_hub_file = None

    proc_dir = Path("data/processed")
    if proc_dir.exists():
        for p in sorted(proc_dir.rglob("*.parquet")):
            schema_names = pq.read_schema(p).names
            if "hub_box" not in schema_names:
                continue  # skip any undeleted old-schema file silently

            meta_pq = pq.read_metadata(p)
            n_rows = meta_pq.num_rows
            f_bytes = p.stat().st_size

            hub_files.append(p)
            latest_hub_file = p
            date_str = p.parent.name
            hub_dates.add(date_str)
            hub_rows += n_rows
            if date_str == today_str:
                hub_today_rows += n_rows
            hub_parquet_bytes += f_bytes

            try:
                sub_tbl = pq.read_table(p, columns=["snapshot_ts", "hub_box"])
                valid_ts = [t for t in sub_tbl.column("snapshot_ts").to_pylist() if t is not None]
                if valid_ts:
                    lo, hi = min(valid_ts), max(valid_ts)
                    min_snap_ts = lo if min_snap_ts is None else min(min_snap_ts, lo)
                    max_snap_ts = hi if max_snap_ts is None else max(max_snap_ts, hi)
                for hb in sub_tbl.column("hub_box").to_pylist():
                    if hb is not None:
                        key = str(hb)
                        hub_row_counts[key] = hub_row_counts.get(key, 0) + 1
            except Exception:
                pass

            t_path = p.with_name(
                p.name.replace("opensky_", "_telemetry_").replace(".parquet", ".json")
            )
            if t_path.exists():
                try:
                    t_meta = json.loads(t_path.read_text(encoding="utf-8"))
                    hub_json_bytes += int(t_meta.get("json_equiv_bytes", 0))
                    hub_polls += int(t_meta.get("polls", 0))
                    if t_meta.get("avg_latency_ms") is not None:
                        latencies_ms.append(float(t_meta["avg_latency_ms"]))
                    if t_meta.get("rate_limit_remaining") is not None:
                        last_rem = str(t_meta["rate_limit_remaining"])
                except Exception:
                    pass

    arr_files, arr_rows = 0, 0
    arr_dir = Path("data/arrivals")
    if arr_dir.exists():
        for p in sorted(arr_dir.rglob("*.parquet")):
            arr_files += 1
            try:
                arr_rows += pq.read_metadata(p).num_rows
            except Exception:
                pass

    wx_files = 0
    wx_dir = Path("data/weather")
    if wx_dir.exists():
        for _ in sorted(wx_dir.rglob("*.json")):
            wx_files += 1

    n_days = max(len(hub_dates), 1) if hub_rows > 0 else 0
    pq_mb = hub_parquet_bytes / (1024 ** 2)
    json_mb = hub_json_bytes / (1024 ** 2)
    ratio = (json_mb / pq_mb) if pq_mb > 0 and json_mb > 0 else 0.0

    elapsed_hr = (
        (max_snap_ts - min_snap_ts) / 3600.0
        if (min_snap_ts and max_snap_ts and max_snap_ts > min_snap_ts)
        else 0.0
    )
    sustained_rec_hr = (hub_rows / elapsed_hr) if elapsed_hr >= 0.05 else 0.0
    sustained_rec_s = sustained_rec_hr / 3600.0
    obs_daily_avg = (hub_rows / n_days) if n_days > 0 else 0.0
    run_rate_24h = sustained_rec_hr * 24.0
    avg_lat_ms = (sum(latencies_ms) / len(latencies_ms)) if latencies_ms else 0.0

    # Save browser preview CSV (latest 100 rows from newest hub_box file)
    if latest_hub_file is not None:
        tbl = pq.read_table(latest_hub_file)
        tail = tbl.slice(max(0, tbl.num_rows - 100)).to_pylist()
        if tail:
            with open(PREVIEW_CSV, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(tail[0].keys()))
                w.writeheader()
                w.writerows(tail)

    # Upsert daily metrics row into metrics/5vs_history.csv (60s schema only)
    hist_path = Path(HISTORY_CSV)
    hist_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "date_utc", "hub_box_files", "hub_box_days", "hub_box_rows", "hub_box_today_rows",
        "hub_box_polls", "hub_parquet_mb", "hub_json_mb", "compression_ratio",
        "elapsed_hr", "sustained_rec_hr", "avg_latency_ms",
        "arrivals_files", "arrivals_rows", "metar_files",
        "rate_limit_remaining", "updated_at_utc",
    ]
    existing = {}
    if hist_path.exists():
        with open(hist_path, "r", newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("date_utc") and r.get("hub_box_files"):
                    existing[r["date_utc"]] = r
    existing[today_str] = {
        "date_utc": today_str,
        "hub_box_files": str(len(hub_files)),
        "hub_box_days": str(n_days),
        "hub_box_rows": str(hub_rows),
        "hub_box_today_rows": str(hub_today_rows),
        "hub_box_polls": str(hub_polls),
        "hub_parquet_mb": f"{pq_mb:.3f}",
        "hub_json_mb": f"{json_mb:.3f}",
        "compression_ratio": f"{ratio:.2f}",
        "elapsed_hr": f"{elapsed_hr:.2f}",
        "sustained_rec_hr": f"{sustained_rec_hr:.2f}",
        "avg_latency_ms": f"{avg_lat_ms:.1f}",
        "arrivals_files": str(arr_files),
        "arrivals_rows": str(arr_rows),
        "metar_files": str(wx_files),
        "rate_limit_remaining": last_rem or "N/A",
        "updated_at_utc": now_utc.isoformat(),
    }
    with open(hist_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for k in sorted(existing.keys()):
            w.writerow({fn: existing[k].get(fn, "") for fn in fieldnames})

    # Per-hub subject rows
    hub_md_rows = []
    for h in sorted(hub_row_counts.keys()):
        lat, lon = HUB_COORDS.get(h, (0.0, 0.0))
        bb = make_bbox(lat, lon)
        name = HUB_NAMES.get(h, h)
        hub_md_rows.append(
            f"| `{h}` | {name} | {fmt_bbox(bb)} | {(2 * HALF_BOX_DEG) ** 2:.2f} sq° | **{hub_row_counts[h]:,}** |"
        )

    # Daily & cumulative log rows
    daily_md_rows = []
    for k in sorted(existing.keys()):
        r = existing[k]
        d_today = fmt_int(r.get("hub_box_today_rows"))
        d_cum = fmt_int(r.get("hub_box_rows"))
        d_files = fmt_int(r.get("hub_box_files"))
        d_polls = fmt_int(r.get("hub_box_polls"))
        d_arr = fmt_int(r.get("arrivals_rows"))
        d_met = fmt_int(r.get("metar_files"))
        d_pq = r.get("hub_parquet_mb") or "0.000"
        d_rem = r.get("rate_limit_remaining") or "N/A"
        daily_md_rows.append(
            f"| `{k}` | {d_today} | **{d_cum}** | {d_files} | {d_polls} | {d_pq} | {d_arr} | {d_met} | `{d_rem}` |"
        )

    min_str = (
        datetime.fromtimestamp(min_snap_ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        if min_snap_ts
        else "N/A"
    )
    max_str = (
        datetime.fromtimestamp(max_snap_ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        if max_snap_ts
        else "N/A"
    )
    vel_str = (
        f"**{sustained_rec_hr:,.2f} rec/hr** ({sustained_rec_s:.4f} rec/s)"
        if elapsed_hr >= 0.05
        else "Accumulating (need >= 3 min span)"
    )
    proj_str = (
        f"{run_rate_24h:,.0f} rec/day (50 min/hr schedule)"
        if elapsed_hr >= 1.0
        else "Accumulating (need >= 1 hr span)"
    )
    comp_str = (
        f"**{pq_mb:.3f} MB vs. {json_mb:.3f} MB ({ratio:.2f}x smaller)**"
        if ratio > 0
        else f"{pq_mb:.3f} MB Parquet"
    )
    hubs_joined = ", ".join(active_hubs)
    rem_str = last_rem or "N/A"
    updated_str = now_utc.strftime("%Y-%m-%d %H:%M:%S UTC")

    lines = [
        "# 5 V's Live Data Collection Report — EEM426/4 Big Data Analytics",
        "",
        "**Course / Subject:** EEM426/4 Big Data Analytics (Semester 1, 2026/2027) — School of Electrical & Electronic Engineering, Universiti Sains Malaysia  ",
        "**Group:** Group 01  ",
        "**Project Title:** Predictive Flight Arrival ETA and Delay Risk Forecasting for Dynamic Airport Gate Allocation  ",
        "**Updated Horizon (Section F):** Short-horizon terminal approach (`15–30 min pre-touchdown`) — Q1: `mins_to_arrival` (`1–45 min`), Q2: `is_extended_approach`  ",
        "**Collection Start / Target End:** `2026-12-22 11:42 UTC` (first valid OAuth2 smoke test; scheduled hourly runs from `12:00 UTC`) → `2026-12-29` (after `03:15 UTC` daily arrivals backfill)  ",
        "**Data Sources:** OpenSky Network `/states/all` & `/flights/arrival` (OAuth2), NOAA Aviation Weather METAR (`rawOb`), OpenFlights `airports.dat`",
        "",
        "---",
        "",
        "## 1. Monitored Airport Hubs (Where Data Is Collected)",
        "",
        f"| ICAO | Airport Name & Location | Bounding Box (`±{HALF_BOX_DEG:.2f}°`) | Box Area | Collected Rows |",
        "| :--- | :--- | :--- | :--- | :--- |",
        *hub_md_rows,
        "",
        "---",
        "",
        f"## 2. Live Calculated 5 V's Summary ({today_str})",
        "",
        f"> **Scope:** Active **60-second OAuth2 terminal-hub pipeline** (`hub_box` schema, hubs: `{hubs_joined}`, `24.01 sq°` each).",
        f"> **Last updated (UTC):** `{updated_str}`",
        "",
        "| Big Data Dimension | Calculated Metric | Value | Measurement Basis |",
        "| :--- | :--- | :--- | :--- |",
        f"| **1. Volume** | Active `hub_box` Raw Rows (`N_total`) | **{hub_rows:,} rows** | `{len(hub_files)}` Parquet batch(es) across `{n_days}` UTC day(s) (`{min_str}` → `{max_str}`) |",
        f"| **1. Volume** | Today's `hub_box` Rows (`{today_str}`) | **{hub_today_rows:,} rows** | Current UTC calendar day |",
        f"| **1. Volume** | Observed Daily Avg / 24h Run-Rate | {obs_daily_avg:,.0f} rec/day / {proj_str} | Actual UTC days vs. `λ_sustained × 24h` |",
        f"| **1. Volume** | `/flights/arrival` Label Rows | **{arr_rows:,} flights** | `{arr_files}` daily Parquet file(s) (`lastSeen` touchdown proxy) |",
        f"| **1. Volume** | Snappy Parquet vs. Compact JSON | {comp_str} | Measured from saved Parquet vs. exact JSON byte size in `_telemetry_*.json` |",
        f"| **2. Velocity** | Configured Cadence | **{interval_sec} s** poll / 50 min per hr | Daily `/flights/arrival` backfill at `03:15 UTC` |",
        f"| **2. Velocity** | Sustained Collection Velocity | {vel_str} | `N_total / Δt_elapsed` (`{elapsed_hr:.2f} hr`, `{hub_polls:,}` polls) |",
        f"| **2. Velocity** | Mean API Latency / Credits Left | `{avg_lat_ms:.0f} ms` / `rem={rem_str}` | From `_telemetry_*.json` headers |",
        f"| **3. Variety** | Integrated Data Sources | **4 schemas / formats** | OpenSky `/states/all` Parquet + `/flights/arrival` Parquet + NOAA METAR JSON (`{wx_files}` files, `rawOb` text) + OpenFlights `airports.dat` CSV |",
        f"| **4. Veracity** | Label & Split Audit | Computed in Colab Cells 4–5 | `median_gap_s`, valid approach legs (`flights_arrival_api` vs. `on_ground_1min <= 10 km`), `lastSeen` vs. `on_ground` diff, zero-leakage leg-grouped split |",
        f"| **5. Value** | Decision Window & Targets | **15–30 min pre-touchdown** | Q1: `mins_to_arrival` (`1–45 min` RMSE/MAE vs. baselines) · Q2: `is_extended_approach` (`>5 min` over train band median) |",
        "",
        "---",
        "",
        "## 3. Daily & Cumulative Log",
        "",
        "| Date (UTC) | Rows That Day | Cumulative Rows | Parquet Files | Polls | Parquet MB | Arrival Rows | METAR Files | Credits Left |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        *daily_md_rows,
    ]
    md = "\n".join(lines) + "\n"
    Path(REPORT_MD).write_text(md, encoding="utf-8")
    print(f"Updated {REPORT_MD}, {HISTORY_CSV}, and {PREVIEW_CSV}")


def run_states(auth: OpenSkyAuth, hubs: list[str], interval_sec: int, duration_min: int) -> None:
    # Pre-flight OAuth2 check: fail fast before fetching METAR or starting the poll loop
    auth.get_headers(force_refresh=True)

    run_dt = datetime.now(timezone.utc)
    try:
        fetch_metar(hubs, run_dt)
    except Exception as exc:
        print(f"[WARN] METAR fetch failed: {exc}")

    rows = []
    poll_count = 0
    latencies = []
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
                resp, lat_ms = api_get(auth, STATES_URL, params, deadline=deadline)
                latencies.append(lat_ms)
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
                        "origin_country": str(s[2]) if s[2] is not None else None,
                        "time_position": safe_float(s[3]),
                        "last_contact": safe_int(s[4]),
                        "longitude": safe_float(s[5]),
                        "latitude": safe_float(s[6]),
                        "baro_altitude": safe_float(s[7]),
                        "on_ground": bool(s[8]) if s[8] is not None else None,
                        "velocity": safe_float(s[9]),
                        "true_track": safe_float(s[10]),
                        "vertical_rate": safe_float(s[11]),
                        "geo_altitude": safe_float(s[13]),
                        "squawk": str(s[14]) if s[14] is not None else None,
                        "spi": bool(s[15]) if s[15] is not None else None,
                        "position_source": safe_int(s[16]),
                        "category": safe_int(s[17]),
                        "hub_box": str(hub),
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
        raise RuntimeError(
            "Zero state rows collected; aborting so no empty commit is pushed."
        )

    out_dir = Path("data/processed") / run_dt.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = run_dt.strftime("%H%M%S")
    pq_path = out_dir / f"opensky_{stamp}.parquet"
    json_equiv_bytes = len(json.dumps(rows, separators=(",", ":")).encode("utf-8"))
    table = pa.Table.from_pylist(rows, schema=STATE_SCHEMA)
    pq.write_table(table, pq_path, compression="snappy")

    meta = {
        "mode": "states",
        "hubs": hubs,
        "box_sq_deg": round((2 * HALF_BOX_DEG) ** 2, 2),
        "interval_sec": interval_sec,
        "polls": poll_count,
        "rows": table.num_rows,
        "parquet_bytes": pq_path.stat().st_size,
        "json_equiv_bytes": json_equiv_bytes,
        "avg_latency_ms": round(sum(latencies) / len(latencies), 1) if latencies else None,
        "rate_limit_remaining": last_remaining,
        "saved_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    (out_dir / f"_telemetry_{stamp}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"Saved {table.num_rows:,} rows ({poll_count} polls, rem={last_remaining}) -> {pq_path}")


def run_arrivals(auth: OpenSkyAuth, hubs: list[str], days_ago: int = 1) -> None:
    # Pre-flight OAuth2 check: fail fast if credentials are invalid
    auth.get_headers(force_refresh=True)

    offsets = [days_ago]
    if days_ago == 1:
        offsets.append(2)

    for offset in offsets:
        target_day = (datetime.now(timezone.utc) - timedelta(days=offset)).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        begin_ts = int(target_day.timestamp())
        end_ts = begin_ts + 86399
        out_dir = Path("data/arrivals") / target_day.strftime("%Y-%m-%d")
        out_dir.mkdir(parents=True, exist_ok=True)

        for hub in hubs:
            out_path = out_dir / f"arrivals_{hub}.parquet"
            if offset == 2 and out_path.exists():
                continue
            resp, _ = api_get(auth, ARRIVALS_URL, {"airport": hub, "begin": begin_ts, "end": end_ts})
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
                    "callsign": str(r.get("callsign")).strip() if r.get("callsign") else None,
                    "firstSeen": safe_int(r.get("firstSeen")),
                    "lastSeen": safe_int(r.get("lastSeen")),
                    "estDepartureAirport": (
                        str(r.get("estDepartureAirport")) if r.get("estDepartureAirport") else None
                    ),
                    "estArrivalAirport": str(r.get("estArrivalAirport") or hub).strip().upper(),
                    "queried_hub": str(hub),
                }
                for r in items
                if r.get("icao24") and r.get("lastSeen") is not None
            ]
            if clean:
                table = pa.Table.from_pylist(clean, schema=ARRIVALS_SCHEMA)
                pq.write_table(table, out_path, compression="snappy")
                print(f"Saved {table.num_rows:,} arrivals -> {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["states", "arrivals"], default="states")
    parser.add_argument("--hubs", nargs="+", default=ACTIVE_HUBS)
    parser.add_argument("--interval-sec", type=int, default=60)
    parser.add_argument("--duration-min", type=int, default=50)
    parser.add_argument("--days-ago", type=int, default=1)
    args = parser.parse_args()

    cid = os.environ.get("OPENSKY_CLIENT_ID", "").strip()
    csec = os.environ.get("OPENSKY_CLIENT_SECRET", "").strip()
    if not cid or not csec:
        raise RuntimeError(
            "OPENSKY_CLIENT_ID or OPENSKY_CLIENT_SECRET is missing or empty in GitHub Secrets."
        )
    auth = OpenSkyAuth(cid, csec)

    if args.mode == "states":
        run_states(auth, args.hubs, args.interval_sec, args.duration_min)
    else:
        run_arrivals(auth, args.hubs, args.days_ago)

    update_live_5vs(args.hubs, args.interval_sec)
