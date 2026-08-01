import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.models import UserRole, LogType, UploadStatus, Severity, AlertStatus


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: UserRole = UserRole.analyst


class UserOut(BaseModel):
    id: uuid.UUID
    full_name: str
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class DashboardSummary(BaseModel):
    """
    Phase 2 update: logs_ingested_today and total_events_ingested are now
    real counts from the database. Alert fields stay at zero on purpose —
    there's no rule engine yet to decide what counts as an "alert" versus
    a plain ingested event. That's Phase 3 (Threat Detection).
    """

    total_alerts: int
    critical_alerts: int
    high_alerts: int
    medium_alerts: int
    low_alerts: int
    total_investigations: int
    logs_ingested_today: int
    total_events_ingested: int


class LogUploadOut(BaseModel):
    id: uuid.UUID
    filename: str
    log_type: LogType
    status: UploadStatus
    uploaded_at: datetime
    processed_at: datetime | None
    error_message: str | None
    event_count: int

    class Config:
        from_attributes = True


class LogEventOut(BaseModel):
    id: uuid.UUID
    timestamp: datetime | None
    hostname: str | None
    username: str | None
    source_ip: str | None
    process_name: str | None
    command_line: str | None
    event_id: str | None
    event_description: str | None
    severity: Severity
    raw: str

    class Config:
        from_attributes = True


class LogEventPage(BaseModel):
    items: list[LogEventOut]
    total: int
    limit: int
    offset: int


class AlertOut(BaseModel):
    id: uuid.UUID
    rule_name: str
    title: str
    description: str
    severity: Severity
    status: AlertStatus
    hostname: str | None
    username: str | None
    source_ip: str | None
    upload_id: uuid.UUID | None
    mitre_technique_id: str | None
    mitre_technique_name: str | None
    mitre_tactic: str | None
    mitre_url: str | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AlertDetail(AlertOut):
    matched_events: list[LogEventOut]


class AlertStatusUpdate(BaseModel):
    status: AlertStatus


class MitreTechniqueOut(BaseModel):
    rule_name: str
    technique_id: str
    technique_name: str
    tactic: str
    url: str
    alert_count: int


class ProviderResultOut(BaseModel):
    provider: str
    configured: bool
    summary: str | None = None
    malicious_score: int | None = None
    country: str | None = None
    asn: str | None = None
    org: str | None = None
    tags: list[str] = []
    error: str | None = None


class ThreatIntelResponse(BaseModel):
    ip: str
    cached: bool
    providers: list[ProviderResultOut]
