# Sample log format

Only synthetic data and the documentation ranges `192.0.2.0/24`,
`198.51.100.0/24`, and `203.0.113.0/24` are used in examples.

Required fields:

- `timestamp`: ISO 8601 date and time
- `ip_address`: IPv4 or IPv6 address
- `event_type`: supported event type
- `endpoint`: requested application path
- `http_method`: request method
- `http_status`: integer from 100 to 599

Optional fields are `username` and `user_agent`.

## CSV

```csv
timestamp,ip_address,event_type,username,endpoint,http_method,http_status,user_agent
2026-07-09T10:00:00Z,192.0.2.10,LOGIN_FAILED,demo@example.com,/api/auth/login,POST,401,Mozilla/5.0
2026-07-09T10:01:00Z,192.0.2.10,LOGIN_FAILED,demo@example.com,/api/auth/login,POST,401,Mozilla/5.0
```

## JSON

```json
[
  {
    "timestamp": "2026-07-09T10:00:00Z",
    "ip_address": "198.51.100.20",
    "event_type": "UNAUTHORIZED_ACCESS",
    "username": null,
    "endpoint": "/admin",
    "http_method": "GET",
    "http_status": 403,
    "user_agent": "Mozilla/5.0"
  }
]
```

Supported event types are `LOGIN_SUCCESS`, `LOGIN_FAILED`, `UNAUTHORIZED_ACCESS`,
`NOT_FOUND`, `RATE_LIMIT_EXCEEDED`, `REQUEST`, and `UNKNOWN`.
