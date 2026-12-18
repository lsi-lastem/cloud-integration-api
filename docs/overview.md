# CUBE Cloud Integration - Overview

Welcome to the LSI Lastem CUBE Cloud Integration API.

This documentation provides technical details for developers who want to access environmental data from LSI Lastem's cloud platform, CUBE, via REST APIs using JSON over HTTPS.

## What is CUBE?

CUBE is the LSI Lastem cloud platform for managing and accessing environmental monitoring data.

Each customer is represented in the platform as an **Organization**, which may own one or more **Applications** used for data collection in different environments.

There are two types of applications:

- **ENVIRO-CUBE**  
  Designed for **outdoor and industrial environments**. It collects data from weather stations, industrial sensors, and other environmental monitoring devices.  
  More info: [ENVIRO-CUBE product page](https://lsi-lastem.com/products/enviro-cube/)

- **INDOOR-CUBE**  
  Designed for **indoor environments**. It collects data from wireless sensor networks for indoor air quality, comfort, and occupancy monitoring.  
  More info: [INDOOR-CUBE product page](https://lsi-lastem.com/products/indoor-cube/)

## Key Concepts

- **Organization**: Your company or entity registered on CUBE.
- **Application**: A logical group of devices, representing a monitoring project (e.g., "Factory Site A", "Office Building").
- **Virtual Station (VSS)**: A group of one or more physical devices in an application. Use the station's `uuid` in data requests.
- **Device**: A physical sensor or station that sends data to the cloud (e.g., weather station, temperature sensor).
- **Measure**: An environmental variable (e.g., temperature, humidity, CO₂, wind speed). Use a `measureKey` listed for the selected station in the configuration response.

## API Use Cases

The API allows you to:

- Retrieve the **list of available devices and their associated measures** in your application.
- Download **time-series data** for selected devices, measures, and time ranges.

## API Limits

To ensure optimal performance and fair usage across all users, the following limits apply to API requests:

- Maximum 5 stations per API call
- Maximum 5 API calls per station per hour
- Maximum data request range: 31 consecutive days

For longer exports, split the date range into consecutive UTC windows. Use the previous window's exclusive `stop` as the next window's inclusive `start` and schedule the requests within the per-station hourly limit.

## How it Works

Each application has its own access credentials:

- `Application ID`
- `Application Secret`
- `Tenant ID`

These credentials are provided by LSI Lastem during subscription and must be included in every API request as custom HTTP headers.

Access is stateless. Send the three headers on every request.

## Environments

| Environment | Base URL |
|-------------|-----------|
| Production  | `https://lsi-lastem.cloud/` |
| Development / Test | `https://lsicp.it/` |

All endpoints are relative to these base URLs.

## Permissions

Set the permissions on the application's access token in the cloud UI under **Application > Access token**.

| Permission | Endpoint |
|---|---|
| `ORG7001` | `GET /api/org/integrations/configs/` |
| `TMS1901` | `POST /api/tms/integrations/data/` |


## Next Steps

- [Make your first request in the test environment](quickstart.md)
- [Read about authentication and headers](authentication.md)
- [See the endpoint reference](endpoints.md)
