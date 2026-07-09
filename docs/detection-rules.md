# Detection rules

All rules are deterministic and operate on one import at a time. A match is a review
signal, not proof of malicious activity.

| Code | Purpose and condition | Window | Base risk | False-positive considerations |
| --- | --- | ---: | ---: | --- |
| `MULTIPLE_FAILED_LOGINS` | At least 5 failed logins from one IP | 10 min | 40 | Forgotten passwords and shared proxies |
| `REPEATED_UNAUTHORIZED_ACCESS` | At least 3 HTTP 401/403 responses from one IP | 5 min | 40 | Expired sessions or misconfigured clients |
| `REPEATED_NOT_FOUND` | At least 20 HTTP 404 responses from one IP | 5 min | 35 | Broken links, crawlers, outdated clients |
| `HIGH_REQUEST_VOLUME` | At least 100 requests from one IP | 1 min | 70 | Load tests, shared gateways, legitimate bursts |
| `SUSPICIOUS_USER_AGENT` | User agent contains curl, python-requests, wget, sqlmap, or unknown-bot | import | 10 | Administration and integration scripts |
| `SAME_USER_MULTIPLE_IPS` | One username appears from at least 3 IPs | 15 min | 40 | VPN, mobile networks, shared accounts |

## Risk adjustments

- Ten or more failed logins add 30 points.
- Targeting `/admin`, `/api/admin`, `/internal`, or `/management` adds 30 points.
- A suspicious user agent adds 10 points to another matching rule.
- Scores are clamped to 0–100.

Severity follows the final score: 0–29 `LOW`, 30–69 `MEDIUM`, and 70–100 `HIGH`.
The suspicious-user-agent rule stays low when it is the only signal.
