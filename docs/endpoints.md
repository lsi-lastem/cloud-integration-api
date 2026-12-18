# API Endpoints

This section describes the main REST API endpoints available for each application (Enviro-CUBE or Indoor-CUBE).

Each application has its own credentials and set of devices.

All endpoints must include the required headers (`X-AppID`, `X-TenantID`, `X-Secret`) as described in [Authentication](authentication.md).

---

## 1. Get Station Configuration

**Endpoint**  
`GET /api/org/integrations/configs/`

**Description**  
Returns the application's virtual stations. Each station includes the physical devices it groups and the environmental measures available for data requests.

**Response Example**
```json
{
  "vss":
  [
    {
      "uuid": "d4e2411281147rwh",
      "name": "GAS SCD41",
      "coords": null,
      "devices": [
        {
          "serial": "D4EB2246",
          "guid": "D4EB2246",
          "product": "SPL.009"
        }
      ],
      "measureKeys": [
        {
          "measureKey": "bt",
          "name": "Batt",
          "precision": 1,
          "unit": "V"
        },
        {
          "measureKey": "VOC_1",
          "name": "VOC",
          "precision": 0,
          "unit": "ppb"
        },
        {
          "measureKey": "GM_2",
          "name": "MisGen1",
          "precision": 2,
          "unit": "n.d."
        },
        {
          "measureKey": "CO2_3",
          "name": "CO2",
          "precision": 0,
          "unit": "ppm"
        },
        {
          "measureKey": "GM_4",
          "name": "MisGen2",
          "precision": 2,
          "unit": "n.d."
        },
        {
          "measureKey": "GM_5",
          "name": "MisGen3",
          "precision": 2,
          "unit": "n.d."
        },
        {
          "measureKey": "GM_6",
          "name": "MisGen4",
          "precision": 2,
          "unit": "n.d."
        },
        {
          "measureKey": "GM_7",
          "name": "MisGen5",
          "precision": 2,
          "unit": "n.d."
        }
      ]
    },
    {
      "uuid": "dc324112811481oo",
      "name": "GAS EE895",
      "coords": null,
      "devices": [
        {
          "serial": "DC32EB99",
          "guid": "DC32EB99",
          "product": "SPL.009FAKE"
        }
      ],
      "measureKeys": [
        {
          "measureKey": "bt",
          "name": "Batt",
          "precision": 1,
          "unit": "V"
        },
        {
          "measureKey": "VOC_1",
          "name": "VOC",
          "precision": 0,
          "unit": "ppb"
        },
        {
          "measureKey": "GM_2",
          "name": "MisGen1",
          "precision": 2,
          "unit": "n.d."
        },
        {
          "measureKey": "CO2_3",
          "name": "CO2",
          "precision": 0,
          "unit": "ppm"
        },
        {
          "measureKey": "GM_4",
          "name": "MisGen2",
          "precision": 2,
          "unit": "n.d."
        },
        {
          "measureKey": "GM_5",
          "name": "MisGen3",
          "precision": 2,
          "unit": "n.d."
        },
        {
          "measureKey": "GM_6",
          "name": "MisGen4",
          "precision": 2,
          "unit": "n.d."
        },
        {
          "measureKey": "GM_7",
          "name": "MisGen5",
          "precision": 2,
          "unit": "n.d."
        }
      ]
    }
  ]
}
```

### Configuration Response Fields

| Field | Meaning |
|---|---|
| `vss` | List of virtual stations in the application. |
| `vss[].uuid` | Virtual station identifier to use in data requests. |
| `vss[].name` | Station display name. |
| `vss[].coords` | Station coordinates, currently returned as `null`. |
| `vss[].devices` | Physical devices grouped in the station. Each entry contains the device's `serial`, `guid`, and `product` code. |
| `vss[].measureKeys` | Available measures. Each entry contains the `measureKey` to send in data requests, the display `name`, the decimal `precision`, and the `unit`. |

---

## 2. Download Time-Series Data

**Endpoint**  
`POST /api/tms/integrations/data/`

**Content-Type**  
`application/json`

**Description**  
Fetches time-series data for selected virtual stations and their measures over a time window of up to 31 consecutive days. Use the station UUIDs and measure keys from the configuration endpoint.

**Request Payload**
```json
{
  "start": "2025-04-24T07:40:00",
  "stop": "2025-04-24T07:42:00",
  "vss": [
    {
      "uuid": "x4e2412031559eqz",
      "measureKeys": [
        "ta",
        "RH_1"
      ]
    }
  ]
}
```
### Data Request Fields

| Field | Meaning |
|---|---|
| `start` | Inclusive start time in UTC, formatted as `YYYY-MM-DDTHH:MM:SS`. |
| `stop` | Exclusive end time in UTC, in the same format as `start`. |
| `vss` | List of virtual stations to query, up to 5 per request. |
| `vss[].uuid` | Virtual station identifier from the configuration response. |
| `vss[].measureKeys` | Array of strings containing the requested measure keys for that station. |

**Response Example**

```json
{
  "vss": [
    {
      "uuid": "x4e2412031559eqz",
      "items": [
        {
          "measureKey": "ta",
          "data": [
            [
              1745480455814,
              20.2
            ],
            [
              1745480485810,
              null
            ],
            [
              1745480515806,
              20.2
            ],
            [
              1745480520000,
              null
            ]
          ]
        },
        {
          "measureKey": "RH_1",
          "data": [
            [
              1745480455814,
              62.0
            ],
            [
              1745480485810,
              null
            ],
            [
              1745480515806,
              62.0
            ],
            [
              1745480520000,
              null
            ]
          ]
        }
      ]
    }
  ]
}
```

### Data Response Fields

| Field | Meaning |
|---|---|
| `vss` | List of virtual stations in the response. |
| `vss[].uuid` | Requested virtual station identifier. |
| `vss[].items` | Measure series for the station. |
| `vss[].items[].measureKey` | Requested measure key. |
| `vss[].items[].data` | List of `[timestamp, value]` pairs. Each timestamp is in Unix epoch milliseconds. A `null` value indicates a timestamp without a measurement value. |

### Empty Results

A successful request can return no samples. Handle both an empty top-level array (`[]`) and a response object with `vss` entries that contain no sample pairs. A pair with a `null` value still includes a timestamp. Preserve millisecond precision when converting timestamps for an export or using them to group observations.

See the [request limits](overview.md#api-limits) and [troubleshooting guide](quickstart.md#diagnose-a-response) for help with a request or response.
