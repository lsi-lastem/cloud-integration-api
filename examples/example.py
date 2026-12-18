#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import csv
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from urllib.parse import urlsplit

import requests


REQUEST_TIME_FORMAT = "%Y-%m-%dT%H:%M:%S"
UTC_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
DEFAULT_STATIONS_PER_REQUEST = 5


def to_date(date_str):
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"Not a valid date: {date_str!r}. Expected YYYY-MM-DD."
        ) from None


def request_stations(session, method, url, description, **kwargs):
    try:
        response = session.request(method, url, timeout=30, allow_redirects=False, **kwargs)
    except requests.RequestException as error:
        raise SystemExit(f"{description} failed ({type(error).__name__}).") from None

    try:
        payload = response.json()
    except ValueError:
        payload = None

    if response.status_code != 200:
        reason = payload.get("reason") if isinstance(payload, dict) else None
        detail = f" ({reason})" if isinstance(reason, str) and reason else ""
        raise SystemExit(f"{description} returned HTTP {response.status_code}{detail}.")

    if not isinstance(payload, dict) or not isinstance(payload.get("vss"), list):
        raise SystemExit(f"{description} returned an invalid response. Expected a JSON object with a vss array.")
    return payload["vss"]


def write_station_csv(station, tenant_id, extraction_time):
    rows = {}
    measure_keys = {}
    for series in station["items"]:
        measure_key = series["measureKey"]
        for timestamp, value in series["data"]:
            if value is None:
                continue
            measure_keys[measure_key] = None
            rows.setdefault(timestamp, {})[measure_key] = value

    output_dir = Path("data") / tenant_id / station["uuid"]
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / f"{extraction_time}.csv"

    with output_file.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["timestamp", *measure_keys])
        for timestamp, readings in sorted(rows.items()):
            sample_time = UTC_EPOCH + timedelta(milliseconds=timestamp)
            time_text = sample_time.isoformat(timespec="milliseconds").replace("+00:00", "Z")
            writer.writerow([time_text, *(readings.get(key, "") for key in measure_keys)])

    print(f"CSV file created for station {station['uuid']} with {len(rows)} rows.")


def main():
    parser = argparse.ArgumentParser(description="Export time-series data from the CUBE Cloud Integration API")
    parser.add_argument("-s", "--start", type=to_date, help="Inclusive start date at UTC midnight (YYYY-MM-DD)")
    parser.add_argument("-e", "--end", type=to_date, help="Exclusive end date at UTC midnight (YYYY-MM-DD)")
    args = parser.parse_args()

    now = datetime.now(timezone.utc).replace(microsecond=0)
    start = args.start if args.start is not None else now - timedelta(days=5)
    stop = args.end if args.end is not None else now
    if start >= stop:
        parser.error("The start date must be earlier than the end date.")

    try:
        credentials = json.loads(Path("credentials.json").read_text(encoding="utf-8"))
        base_url = credentials["url"].rstrip("/")
        url = urlsplit(base_url)
        tenant_id = credentials["tenant-id"]
        headers = {
            "X-AppID": credentials["app-id"],
            "X-TenantID": tenant_id,
            "X-Secret": credentials["app-secret"],
        }
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        raise SystemExit("Load a valid credentials.json profile with credential-manager.py apply.") from None

    if url.scheme != "https" or not url.hostname or url.username or url.password or url.query or url.fragment:
        raise SystemExit("The URL in credentials.json must be an HTTPS base URL.")
    if any(not isinstance(value, str) or not value.strip() for value in headers.values()):
        raise SystemExit("The application ID, tenant ID, and secret must be non-empty strings.")

    with requests.Session() as session:
        session.headers.update(headers)
        print("Fetching station configuration...")
        stations = request_stations(
            session, "GET", f"{base_url}/api/org/integrations/configs/", "Configuration request"
        )
        selection = [
            {"uuid": station["uuid"], "measureKeys": [measure["measureKey"] for measure in station["measureKeys"]]}
            for station in stations
            if station["measureKeys"]
        ][:DEFAULT_STATIONS_PER_REQUEST]
        if not selection:
            print("This application has no stations with configured measures.")
            return

        payload = {
            "start": start.strftime(REQUEST_TIME_FORMAT),
            "stop": stop.strftime(REQUEST_TIME_FORMAT),
            "vss": selection,
        }
        print("Fetching time-series data for the selected stations...")
        result = request_stations(
            session, "POST", f"{base_url}/api/tms/integrations/data/", "Data request", json=payload
        )

    if not result:
        print("No stations were returned. No CSV files created.")
        return

    extraction_time = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H-%M-%S")
    for station in result:
        write_station_csv(station, tenant_id, extraction_time)


if __name__ == "__main__":
    main()
