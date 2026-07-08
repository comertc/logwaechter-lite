from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EventResponse(BaseModel):
    id: int
    timestamp: datetime
    ip_address: str
    event_type: str
    username: str | None
    endpoint: str
    http_method: str
    http_status: int
    user_agent: str | None

    model_config = ConfigDict(from_attributes=True)


class PaginatedEvents(BaseModel):
    items: list[EventResponse]
    total: int
    page: int
    page_size: int


class AlertResponse(BaseModel):
    id: int
    source_ip: str | None
    severity: str
    risk_score: int
    title: str
    description: str
    first_seen: datetime
    last_seen: datetime
    event_count: int
    status: str
    created_at: datetime
    rule_code: str
    rule_name: str


class AlertDetail(AlertResponse):
    related_events: list[EventResponse]
    recommended_actions: list[str]


class AlertStatusUpdate(BaseModel):
    status: str = Field(pattern="^(OPEN|REVIEWED|DISMISSED)$")


class DetectionRuleResponse(BaseModel):
    id: int
    code: str
    name: str
    description: str
    severity: str
    threshold: int
    time_window_minutes: int
    enabled: bool

    model_config = ConfigDict(from_attributes=True)


class SourceIpCount(BaseModel):
    source_ip: str
    alert_count: int


class HourlyEventCount(BaseModel):
    hour: datetime
    event_count: int


class DashboardSummary(BaseModel):
    total_events: int
    failed_logins: int
    unauthorized_access_attempts: int
    suspicious_ips: int
    low_alerts: int
    medium_alerts: int
    high_alerts: int
    recent_alerts: list[AlertResponse]
    top_source_ips: list[SourceIpCount]
    events_last_24_hours: list[HourlyEventCount]
