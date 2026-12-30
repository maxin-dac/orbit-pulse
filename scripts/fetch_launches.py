"""Fetch orbital launches from Launch Library 2 and write the dataset used by the application.

The script queries the public Launch Library 2 API for upcoming launches and for
launches performed during the past twelve months, flattens the responses into a CSV
file and stores a refresh metadata file. Upcoming coverage is a rolling window that
extends beyond the current launch list, so new flights keep appearing at the bottom
of the calendar as launches take place. It only relies on the Python standard
library so that the scheduled workflow stays dependency free.
"""

import csv
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE_URL = "https://ll.thespacedevs.com/2.3.0/launches"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CSV_PATH = DATA_DIR / "launches.csv"
META_PATH = DATA_DIR / "last_refresh.json"

PAGE_SIZE = 100
REQUEST_PAUSE = 4.5
MAX_ATTEMPTS = 4
PREVIOUS_DAYS = 365
PREVIOUS_LIMIT = 500
PREVIOUS_MIN = 100
UPCOMING_LIMIT = 500
UPCOMING_MIN = 120
UPCOMING_HORIZON_DAYS = 730
HEADERS = {"User-Agent": "missions-spatiales-app/1.0"}

FIELDS = [
    "id",
    "name",
    "designator",
    "status",
    "status_abbrev",
    "net",
    "window_start",
    "window_end",
    "rocket",
    "rocket_family",
    "manufacturer",
    "provider",
    "provider_type",
    "provider_country",
    "site",
    "pad",
    "pad_country",
    "latitude",
    "longitude",
    "mission",
    "mission_type",
    "orbit",
    "mission_description",
]


def request_page(endpoint: str, params: dict) -> dict:
    query = "&".join(f"{key}={value}" for key, value in params.items())
    url = f"{BASE_URL}/{endpoint}/?{query}"
    for attempt in range(MAX_ATTEMPTS):
        try:
            request = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=40) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            retryable = error.code in (429, 500, 502, 503, 504)
            if retryable and attempt < MAX_ATTEMPTS - 1:
                wait = 30 if error.code == 429 else 10
                print(f"HTTP {error.code}, retrying in {wait}s", flush=True)
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if attempt < MAX_ATTEMPTS - 1:
                print("Network error, retrying in 10s", flush=True)
                time.sleep(10)
                continue
            raise
    raise RuntimeError(f"Request failed: {url}")


def collect(endpoint: str, extra_params: dict, limit: int) -> list:
    results = []
    offset = 0
    while len(results) < limit:
        params = {"limit": PAGE_SIZE, "offset": offset, "mode": "detailed", **extra_params}
        page = request_page(endpoint, params)
        batch = page.get("results") or []
        if not batch:
            break
        results.extend(batch)
        if not page.get("next"):
            break
        offset += PAGE_SIZE
        time.sleep(REQUEST_PAUSE)
    return results[:limit]


def clean_text(value) -> str:
    if not value:
        return ""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", str(value))
    text = re.sub(r"<[^>]+>", " ", text)
    text = (
        text.replace("&amp;", "&")
        .replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&quot;", '"')
    )
    return re.sub(r"\s+", " ", text).strip()


def flatten(item: dict) -> dict:
    rocket = item.get("rocket") or {}
    config = rocket.get("configuration") or {}
    families = config.get("families") or []
    manufacturer = config.get("manufacturer") or {}
    provider = item.get("launch_service_provider") or {}
    provider_countries = provider.get("country") or []
    pad = item.get("pad") or {}
    pad_country = pad.get("country") or {}
    location = pad.get("location") or {}
    mission = item.get("mission") or {}
    orbit = mission.get("orbit") or {}
    status = item.get("status") or {}
    return {
        "id": item.get("id") or "",
        "name": clean_text(item.get("name")),
        "designator": item.get("launch_designator") or "",
        "status": status.get("name") or "",
        "status_abbrev": status.get("abbrev") or "",
        "net": item.get("net") or "",
        "window_start": item.get("window_start") or "",
        "window_end": item.get("window_end") or "",
        "rocket": clean_text(config.get("name")),
        "rocket_family": clean_text(families[0].get("name")) if families else "",
        "manufacturer": clean_text(manufacturer.get("name")),
        "provider": clean_text(provider.get("name")),
        "provider_type": (provider.get("type") or {}).get("name") or "",
        "provider_country": clean_text(provider_countries[0].get("name")) if provider_countries else "",
        "site": clean_text(location.get("name")) or clean_text(pad.get("name")),
        "pad": clean_text(pad.get("name")),
        "pad_country": clean_text(pad_country.get("name")),
        "latitude": pad.get("latitude"),
        "longitude": pad.get("longitude"),
        "mission": clean_text(mission.get("name")),
        "mission_type": mission.get("type") or "",
        "orbit": clean_text(orbit.get("name")),
        "mission_description": clean_text(mission.get("description")),
    }


def parse_net(value: str):
    if not value:
        return None
    try:
        stamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp


def main() -> int:
    now = datetime.now(timezone.utc)
    since = (now - timedelta(days=PREVIOUS_DAYS)).strftime("%Y-%m-%d")
    horizon = now + timedelta(days=UPCOMING_HORIZON_DAYS)
    print(f"Fetching launches since {since}", flush=True)
    previous = collect("previous", {"net__gte": since}, PREVIOUS_LIMIT)
    print(f"{len(previous)} past launches collected", flush=True)
    time.sleep(REQUEST_PAUSE)
    upcoming_all = collect("upcoming", {}, UPCOMING_LIMIT)
    print(f"{len(upcoming_all)} upcoming launches collected", flush=True)
    upcoming = [
        item
        for item in upcoming_all
        if (parse_net(item.get("net") or "") or horizon) <= horizon
    ]
    if len(upcoming) < UPCOMING_MIN:
        upcoming = upcoming_all[:UPCOMING_MIN]
    print(
        f"{len(upcoming)} upcoming launches kept up to {horizon.strftime('%Y-%m-%d')}",
        flush=True,
    )
    if len(previous) < PREVIOUS_MIN or len(upcoming_all) < UPCOMING_MIN:
        print("Incomplete fetch, existing dataset kept", flush=True)
        return 1

    rows = {}
    for item in previous + upcoming:
        row = flatten(item)
        if row["net"]:
            rows.setdefault(row["id"], row)
    ordered = sorted(rows.values(), key=lambda row: row["net"])

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with CSV_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(ordered)

    meta = {
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "previous": len(previous),
        "upcoming": len(upcoming),
        "upcoming_horizon": horizon.strftime("%Y-%m-%d"),
        "total": len(ordered),
    }
    META_PATH.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"{len(ordered)} launches written to {CSV_PATH}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
