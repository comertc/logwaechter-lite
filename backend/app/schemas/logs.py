from datetime import datetime
from ipaddress import ip_address

from pydantic import BaseModel, ConfigDict, Field, field_validator

ALLOWED_EVENT_TYPES = {
    "LOGIN_SUCCESS",
    "LOGIN_FAILED",
    "UNAUTHORIZED_ACCESS",
    "NOT_FOUND",
    "RATE_LIMIT_EXCEEDED",
    "REQUEST",
    "UNKNOWN",
}


class LogEventInput(BaseModel):
    timestamp: datetime
    ip_address: str
    event_type: str
    username: str | None = Field(default=None, max_length=320)
    endpoint: str = Field(min_length=1, max_length=500)
    http_method: str = Field(min_length=1, max_length=10)
    http_status: int = Field(ge=100, le=599)
    user_agent: str | None = Field(default=None, max_length=500)

    @field_validator("ip_address")
    @classmethod
    def validate_ip(cls, value: str) -> str:
        return str(ip_address(value))

    @field_validator("event_type")
    @classmethod
    def validate_event_type(cls, value: str) -> str:
        normalized = value.upper()
        if normalized not in ALLOWED_EVENT_TYPES:
            raise ValueError("Unsupported event type")
        return normalized

    @field_validator("http_method")
    @classmethod
    def normalize_method(cls, value: str) -> str:
        return value.upper()


class ImportResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    total_rows: int
    valid_rows: int
    invalid_rows: int
    imported_at: datetime
    alerts_created: int = 0

    model_config = ConfigDict(from_attributes=True)
