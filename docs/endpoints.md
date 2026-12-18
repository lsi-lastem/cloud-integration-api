# API Endpoints

The integration API reads virtual-station configuration and time-series data for an ENVIRO-CUBE or INDOOR-CUBE application. Send the three [authentication headers](authentication.md) with both endpoints.

## Get Station Configuration

`GET /api/org/integrations/configs/`

Returns the application's virtual stations, the physical devices grouped in each station, and the measures available for data requests.

### Response Example

```json
{
  "vss": [
    {
      "uuid": "station-001",
      "name": "Weather Station",
      "coords": {"lat": 45.0, "lon": 9.0},
      "devices": [
        {"serial": "SAMPLE001", "guid": "SAMPLE001", "product": "SPL.009"}
      ],
      "measureKeys": [
        {"measureKey": "ta", "name": "Air temperature", "precision": 1, "unit": "°C"},
        {"measureKey": "RH_1", "name": "Relative humidity", "precision": 1, "unit": "%"}
      ]
    }
  ]
}
```

| Field | Meaning |
|---|---|
| `vss` | List of virtual stations in the application. |
| `vss[].uuid` | Virtual station identifier to use in data requests. |
| `vss[].name` | Station display name. |
| `vss[].coords` | Object with numeric latitude (`lat`) and longitude (`lon`) in decimal degrees, or `null` when coordinates are unavailable. |
| `vss[].devices` | Physical devices grouped in the station. Each entry contains the device's `serial`, `guid`, and `product` code. |
| `vss[].measureKeys` | Available measures. Each entry contains the `measureKey` to send in data requests, the display `name`, the decimal `precision`, and the `unit`. The list may be empty. |

## Download Time-Series Data

`POST /api/tms/integrations/data/`

Send the request body as `application/json`. Use the station identifiers and measure keys from the configuration endpoint. See the [request limits](overview.md#api-limits).

### Request Example

```json
{
  "start": "2025-04-24T07:40:00",
  "stop": "2025-04-24T07:42:00",
  "vss": [
    {
      "uuid": "station-001",
      "measureKeys": ["ta", "RH_1"]
    }
  ]
}
```

| Field | Meaning |
|---|---|
| `start` | Inclusive start time in UTC, formatted as `YYYY-MM-DDTHH:MM:SS`. |
| `stop` | Exclusive end time in UTC, in the same format as `start`. |
| `vss` | List of virtual stations to query. The default limit is 5 per request. |
| `vss[].uuid` | Virtual station identifier from the configuration response. |
| `vss[].measureKeys` | Array of strings containing the requested measure keys for that station. |

### Response Example

```json
{
  "vss": [
    {
      "uuid": "station-001",
      "items": [
        {
          "measureKey": "ta",
          "data": [[1745480455814, 20.2], [1745480515806, 20.3]]
        },
        {
          "measureKey": "RH_1",
          "data": [[1745480455814, 62.0], [1745480515806, 61.9]]
        }
      ]
    }
  ]
}
```

| Field | Meaning |
|---|---|
| `vss` | List of virtual stations in the response. |
| `vss[].uuid` | Requested virtual station identifier. |
| `vss[].items` | Measure series for the station. The list may be empty. |
| `vss[].items[].measureKey` | Requested measure key. |
| `vss[].items[].data` | List of `[timestamp, value]` pairs with Unix epoch timestamps in milliseconds and numeric values. The API omits readings with missing values. |

### Empty Results

A successful response is an object containing `vss`. A request with `"vss": []` returns `{"vss": []}`. When a selected station has no measurements in the interval, its `items` list can be empty, and a series may have an empty `data` list. Keep millisecond precision when converting timestamps for an export or grouping observations.

## Error Responses

| Status | Meaning |
|---|---|
| `400 Bad Request` | A data request failed validation. For example, the time window or a request quota exceeded its limit. Check the JSON `reason` field when present. |
| `401 Unauthorized` | Check that all three authentication headers are present and that the credentials are valid for the selected environment. |
| `403 Forbidden` | Check that the application's access token has the [required permission](overview.md#permissions). |

See the [quickstart troubleshooting guide](quickstart.md#diagnose-a-response) for how to diagnose failed requests.
