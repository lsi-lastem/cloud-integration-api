# CUBE Integration Quickstart

Use the development and test environment at `https://lsicp.it` for your first request. You need the Application ID, Tenant ID, and Application Secret for a test application, with the [permissions for both endpoints](overview.md#permissions).

## Read Configuration and Time-Series Data

Install the HTTP client in a Python virtual environment.

```bash
python3 -m venv ~/.venvs/cube-integration
source ~/.venvs/cube-integration/bin/activate
python -m pip install requests
```

Save the following as `cube_quickstart.py` and run `python cube_quickstart.py`. It prompts for the secret without echoing it, lists the stations in the application, and lets you select a station and measure to query over the previous 24 hours in UTC.

```python
from datetime import datetime, timedelta, timezone
from getpass import getpass

import requests

base_url = "https://lsicp.it"
headers = {
    "X-AppID": input("Application ID: ").strip(),
    "X-TenantID": input("Tenant ID: ").strip(),
    "X-Secret": getpass("Application Secret: ").strip(),
}

with requests.Session() as session:
    session.headers.update(headers)
    config = session.get(
        f"{base_url}/api/org/integrations/configs/",
        timeout=20,
        allow_redirects=False,
    )
    if config.status_code != 200:
        raise SystemExit(f"Configuration request returned HTTP {config.status_code}")

    stations = {
        entry["uuid"]: entry
        for entry in config.json()["vss"]
        if entry.get("measureKeys")
    }
    if not stations:
        raise SystemExit("This application has no stations with configured measures.")

    for station_uuid, entry in stations.items():
        print(f"{station_uuid}  {entry['name']}")

    station_uuid = input("Station UUID: ").strip()
    if station_uuid not in stations:
        raise SystemExit("Choose a station UUID from the configuration list.")

    measure_keys = [measure["measureKey"] for measure in stations[station_uuid]["measureKeys"]]
    print("Available measure keys: " + ", ".join(measure_keys))
    measure_key = input("Measure key: ").strip()
    if measure_key not in measure_keys:
        raise SystemExit("Choose a measure key listed for this station.")

    stop = datetime.now(timezone.utc).replace(microsecond=0)
    start = stop - timedelta(days=1)
    payload = {
        "start": start.strftime("%Y-%m-%dT%H:%M:%S"),
        "stop": stop.strftime("%Y-%m-%dT%H:%M:%S"),
        "vss": [{"uuid": station_uuid, "measureKeys": [measure_key]}],
    }

    response = session.post(
        f"{base_url}/api/tms/integrations/data/",
        json=payload,
        timeout=20,
        allow_redirects=False,
    )
    if response.status_code != 200:
        raise SystemExit(f"Data request returned HTTP {response.status_code}")

    data = response.json()
    sample_count = sum(
        len(item["data"])
        for result_station in data["vss"]
        for item in result_station["items"]
    )

print(f"Station {station_uuid}, measure {measure_key}")
print(f"Samples returned: {sample_count}")
```

If you receive zero samples, use a station and measure known to have recorded data in the requested interval. Use the station `uuid` and one of its `measureKey` values from the configuration response. See the [endpoint reference](endpoints.md) for request and response examples and the [request limits](overview.md#api-limits) before expanding the query.

## Diagnose a Response

| Result | What to check |
|---|---|
| `401 Unauthorized` | Confirm that the credentials belong to the selected environment. Check all three header values and confirm that the application's credentials are still active. |
| `400 Bad Request` | Check the JSON `reason` field when present. Verify the request body and UTC time window. If the hourly quota is exhausted, wait for the next UTC clock hour. |
| `403 Forbidden` | Check the token permissions. Configuration access uses `ORG7001` and data access uses `TMS1901`. |
| `200 OK` with no samples | Check the chosen station, measure, and UTC interval. An empty query result still has the top-level `vss` field. |

## Run the CSV Example

The repository includes a [credential manager](../examples/credential-manager.py) and a [CSV export example](../examples/example.py). Run them from `examples/` so that credential files and exports are covered by the repository's `.gitignore`.

```bash
cd examples
python credential-manager.py add --name cube-test
python credential-manager.py apply --name cube-test
python example.py --start 2025-04-24 --end 2025-04-25
```

When adding the profile, enter `dev` for the URL to select `https://lsicp.it`. The manager prompts for the secret without echoing it and stores the profile in `credentials/cube-test.json` and `apply` copies it to `credentials.json`. Both files store the secret in plaintext, and the `show` command displays it.

Replace the example dates with a UTC interval that contains measurements. The `--start` and `--end` arguments set inclusive and exclusive bounds at UTC midnight. Without these flags, the script requests the previous five days. It selects all measures from up to five virtual stations that have configured measures and writes a CSV for each station returned under `data/<tenant-id>/<station-uuid>/`.

Both examples verify the server’s TLS certificate. The CSV exporter groups samples by their exact epoch millisecond and writes UTC timestamps such as `2025-04-24T07:40:55.814Z`. A station with no sample pairs produces a header-only CSV. An empty `vss` list produces no files.
