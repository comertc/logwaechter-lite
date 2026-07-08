from collections import defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.detection.risk import clamp_risk_score, severity_for_score
from app.detection.rules import RULE_DEFINITIONS
from app.models.alert import SecurityAlert
from app.models.detection_rule import DetectionRule
from app.models.log_event import LogEvent

SUSPICIOUS_AGENTS = ("curl", "python-requests", "wget", "sqlmap", "unknown-bot")
ADMIN_PREFIXES = ("/admin", "/api/admin", "/internal", "/management")


@dataclass
class AlertCandidate:
    rule_code: str
    source_ip: str | None
    risk_score: int
    title: str
    description: str
    events: list[LogEvent]


def ensure_detection_rules(db: Session) -> dict[str, DetectionRule]:
    existing = {rule.code: rule for rule in db.scalars(select(DetectionRule)).all()}
    for definition in RULE_DEFINITIONS:
        if definition["code"] not in existing:
            rule = DetectionRule(**definition, enabled=True)
            db.add(rule)
            existing[rule.code] = rule
    db.flush()
    return existing


def run_detection(db: Session, user_id: int, events: list[LogEvent]) -> list[SecurityAlert]:
    rules = ensure_detection_rules(db)
    candidates = [
        *_detect_failed_logins(events),
        *_detect_unauthorized(events),
        *_detect_not_found(events),
        *_detect_high_volume(events),
        *_detect_suspicious_agents(events),
        *_detect_multiple_ips(events),
    ]
    alerts: list[SecurityAlert] = []
    for candidate in candidates:
        rule = rules[candidate.rule_code]
        if not rule.enabled:
            continue
        score = clamp_risk_score(candidate.risk_score)
        alert = SecurityAlert(
            user_id=user_id,
            rule_id=rule.id,
            source_ip=candidate.source_ip,
            severity=severity_for_score(score),
            risk_score=score,
            title=candidate.title,
            description=candidate.description,
            first_seen=min(event.timestamp for event in candidate.events),
            last_seen=max(event.timestamp for event in candidate.events),
            event_count=len(candidate.events),
            status="OPEN",
        )
        db.add(alert)
        alerts.append(alert)
    db.flush()
    return alerts


def _group_by_ip(events: Iterable[LogEvent]) -> dict[str, list[LogEvent]]:
    grouped: dict[str, list[LogEvent]] = defaultdict(list)
    for event in events:
        grouped[event.ip_address].append(event)
    return grouped


def _largest_window(
    events: Iterable[LogEvent],
    minutes: int,
    predicate: Callable[[LogEvent], bool] = lambda event: True,
) -> list[LogEvent]:
    ordered = sorted(
        (event for event in events if predicate(event)),
        key=lambda event: event.timestamp,
    )
    best: list[LogEvent] = []
    start = 0
    for end, event in enumerate(ordered):
        while event.timestamp - ordered[start].timestamp > timedelta(minutes=minutes):
            start += 1
        if end - start + 1 > len(best):
            best = ordered[start : end + 1]
    return best


def _agent_bonus(events: Iterable[LogEvent]) -> int:
    return 10 if any(_is_suspicious_agent(event) for event in events) else 0


def _is_suspicious_agent(event: LogEvent) -> bool:
    agent = (event.user_agent or "").lower()
    return any(value in agent for value in SUSPICIOUS_AGENTS)


def _detect_failed_logins(events: list[LogEvent]) -> list[AlertCandidate]:
    results = []
    for source_ip, grouped in _group_by_ip(events).items():
        window = _largest_window(grouped, 10, lambda event: event.event_type == "LOGIN_FAILED")
        if len(window) >= 5:
            score = 40 + (30 if len(window) >= 10 else 0) + _agent_bonus(window)
            results.append(
                AlertCandidate(
                    "MULTIPLE_FAILED_LOGINS",
                    source_ip,
                    score,
                    "Multiple failed login attempts",
                    "Repeated failed logins should be reviewed for account abuse or user error.",
                    window,
                )
            )
    return results


def _detect_unauthorized(events: list[LogEvent]) -> list[AlertCandidate]:
    results = []
    for source_ip, grouped in _group_by_ip(events).items():
        window = _largest_window(grouped, 5, lambda event: event.http_status in {401, 403})
        if len(window) >= 3:
            admin_targeted = any(
                event.endpoint.startswith(prefix) for event in window for prefix in ADMIN_PREFIXES
            )
            score = 40 + (30 if admin_targeted else 0) + _agent_bonus(window)
            results.append(
                AlertCandidate(
                    "REPEATED_UNAUTHORIZED_ACCESS",
                    source_ip,
                    score,
                    "Repeated unauthorized access",
                    "Repeated denied requests require access-control and source review.",
                    window,
                )
            )
    return results


def _detect_not_found(events: list[LogEvent]) -> list[AlertCandidate]:
    results = []
    for source_ip, grouped in _group_by_ip(events).items():
        window = _largest_window(grouped, 5, lambda event: event.http_status == 404)
        if len(window) >= 20:
            results.append(
                AlertCandidate(
                    "REPEATED_NOT_FOUND",
                    source_ip,
                    35 + _agent_bonus(window),
                    "Repeated not found requests",
                    "Many missing paths were requested; benign broken links can also cause this.",
                    window,
                )
            )
    return results


def _detect_high_volume(events: list[LogEvent]) -> list[AlertCandidate]:
    results = []
    for source_ip, grouped in _group_by_ip(events).items():
        window = _largest_window(grouped, 1)
        if len(window) >= 100:
            results.append(
                AlertCandidate(
                    "HIGH_REQUEST_VOLUME",
                    source_ip,
                    70 + _agent_bonus(window),
                    "High request volume",
                    "The traffic may be automated, abusive, or an expected load spike.",
                    window,
                )
            )
    return results


def _detect_suspicious_agents(events: list[LogEvent]) -> list[AlertCandidate]:
    results = []
    for source_ip, grouped in _group_by_ip(events).items():
        matching = [event for event in grouped if _is_suspicious_agent(event)]
        if matching and not any(
            len(_largest_window(grouped, minutes, predicate)) >= threshold
            for minutes, threshold, predicate in (
                (10, 5, lambda event: event.event_type == "LOGIN_FAILED"),
                (5, 3, lambda event: event.http_status in {401, 403}),
                (5, 20, lambda event: event.http_status == 404),
                (1, 100, lambda event: True),
            )
        ):
            results.append(
                AlertCandidate(
                    "SUSPICIOUS_USER_AGENT",
                    source_ip,
                    10,
                    "Tool-like user agent observed",
                    "The user agent is a weak signal and may represent legitimate administration.",
                    matching,
                )
            )
    return results


def _detect_multiple_ips(events: list[LogEvent]) -> list[AlertCandidate]:
    grouped: dict[str, list[LogEvent]] = defaultdict(list)
    for event in events:
        if event.username and event.event_type in {"LOGIN_SUCCESS", "LOGIN_FAILED"}:
            grouped[event.username].append(event)

    results = []
    for username, user_events in grouped.items():
        ordered = sorted(user_events, key=lambda event: event.timestamp)
        for start, first in enumerate(ordered):
            window = [
                event
                for event in ordered[start:]
                if event.timestamp - first.timestamp <= timedelta(minutes=15)
            ]
            if len({event.ip_address for event in window}) >= 3:
                results.append(
                    AlertCandidate(
                        "SAME_USER_MULTIPLE_IPS",
                        None,
                        40 + _agent_bonus(window),
                        "Account activity from multiple IPs",
                        f"{username} appeared from several IPs; VPN or mobile use may explain it.",
                        window,
                    )
                )
                break
    return results
