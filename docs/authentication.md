# Authentication & Access

The CUBE API authenticates every request using three HTTP headers provided by LSI Lastem when subscribing to the service.

## Required Headers

Each API request must include the following custom headers:

| Header Name   | Description                    |
|---------------|--------------------------------|
| `X-AppID`     | The Application ID             |
| `X-TenantID`  | The Tenant ID (your organization) |
| `X-Secret`    | The Application Secret         |

Example:
```http
X-AppID: 12345678-abcd-90ab-cdef-1234567890ab
X-TenantID: tenant-001
X-Secret: abcdef1234567890abcdef1234567890
```

## Content-Type

For all `POST` API requests, you must specify the request body as JSON:

```
Content-Type: application/json
```

## Environments

Choose the appropriate base URL depending on your usage:

| Purpose       | Base URL                      |
|---------------|-------------------------------|
| Production    | `https://lsi-lastem.cloud/`   |
| Development/Test | `https://lsicp.it/`        |

Use the base URL for the environment in which the credentials were issued. All API paths are relative to that URL. Check the [application permissions](overview.md#permissions) for each endpoint you intend to call.

## Security Note

- Keep the Application Secret out of source control, logs, and support tickets.
- Use HTTPS with certificate verification enabled. The [quickstart](quickstart.md) uses the HTTP client's default certificate verification.
- You can request new credentials if needed by contacting LSI Lastem support.
