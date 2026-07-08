from typing import TypedDict


class RuleDefinition(TypedDict):
    code: str
    name: str
    description: str
    severity: str
    threshold: int
    time_window_minutes: int


RULE_DEFINITIONS: list[RuleDefinition] = [
    {
        "code": "MULTIPLE_FAILED_LOGINS",
        "name": "Multiple Failed Logins",
        "description": "Repeated failed logins from one source in a short time.",
        "severity": "MEDIUM",
        "threshold": 5,
        "time_window_minutes": 10,
    },
    {
        "code": "REPEATED_UNAUTHORIZED_ACCESS",
        "name": "Repeated Unauthorized Access",
        "description": "Repeated 401 or 403 responses from one source.",
        "severity": "MEDIUM",
        "threshold": 3,
        "time_window_minutes": 5,
    },
    {
        "code": "REPEATED_NOT_FOUND",
        "name": "Repeated Not Found Requests",
        "description": "Many 404 responses; this can also result from benign broken links.",
        "severity": "MEDIUM",
        "threshold": 20,
        "time_window_minutes": 5,
    },
    {
        "code": "HIGH_REQUEST_VOLUME",
        "name": "High Request Volume",
        "description": "Unusually high traffic that may be automation, abuse, or normal load.",
        "severity": "HIGH",
        "threshold": 100,
        "time_window_minutes": 1,
    },
    {
        "code": "SUSPICIOUS_USER_AGENT",
        "name": "Suspicious User Agent",
        "description": "A tool-like user agent that is only a weak signal by itself.",
        "severity": "LOW",
        "threshold": 1,
        "time_window_minutes": 1,
    },
    {
        "code": "SAME_USER_MULTIPLE_IPS",
        "name": "Same User, Multiple IPs",
        "description": "One account used from several IPs; VPNs or mobile networks may explain it.",
        "severity": "MEDIUM",
        "threshold": 3,
        "time_window_minutes": 15,
    },
]
