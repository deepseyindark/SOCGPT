import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Boolean, DateTime, Enum, Integer, ForeignKey, Text, Table
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class UserRole(str, enum.Enum):
    admin = "admin"
    manager = "manager"
    analyst = "analyst"


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.analyst)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class LogType(str, enum.Enum):
    windows_evtx = "windows_evtx"
    sysmon = "sysmon"
    csv = "csv"
    json = "json"
    txt = "txt"
    cloudtrail = "cloudtrail"
    azure = "azure"


class UploadStatus(str, enum.Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class Severity(str, enum.Enum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"
    info = "info"


class LogUpload(Base):
    """One uploaded file. The file itself is parsed in the background into
    many LogEvent rows — this row tracks the job's progress and outcome."""

    __tablename__ = "log_uploads"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename = Column(String, nullable=False)
    log_type = Column(Enum(LogType), nullable=False)
    status = Column(Enum(UploadStatus), nullable=False, default=UploadStatus.pending)
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    uploaded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    processed_at = Column(DateTime, nullable=True)
    error_message = Column(String, nullable=True)
    event_count = Column(Integer, nullable=False, default=0)

    events = relationship("LogEvent", backref="upload", cascade="all, delete-orphan")


class LogEvent(Base):
    """A single normalized event parsed out of an uploaded log file.

    Different source formats (EVTX, CSV, CloudTrail JSON, Azure JSON, plain
    text) all get mapped onto these same columns so the rest of the app
    (dashboard, and later MITRE mapping / detection) doesn't need to know
    which format an event originally came from.
    """

    __tablename__ = "log_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    upload_id = Column(UUID(as_uuid=True), ForeignKey("log_uploads.id"), nullable=False, index=True)

    timestamp = Column(DateTime, nullable=True, index=True)
    hostname = Column(String, nullable=True)
    username = Column(String, nullable=True)
    source_ip = Column(String, nullable=True)
    process_name = Column(String, nullable=True)
    command_line = Column(Text, nullable=True)
    event_id = Column(String, nullable=True, index=True)
    event_description = Column(String, nullable=True)

    # Defaults to "info" in Phase 2 because there is no detection engine yet
    # to justify a higher severity. Phase 3 (Threat Detection) is what
    # actually assigns critical/high/medium/low based on rules.
    severity = Column(Enum(Severity), nullable=False, default=Severity.info)

    raw = Column(Text, nullable=False)  # original record, JSON-encoded, for drill-down
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class AlertStatus(str, enum.Enum):
    open = "open"
    acknowledged = "acknowledged"
    resolved = "resolved"


# Many-to-many: one alert can be backed by several events (e.g. five failed
# logons that together trigger a brute-force alert), and — less commonly —
# one event could in principle contribute to more than one alert.
alert_events = Table(
    "alert_events",
    Base.metadata,
    Column("alert_id", UUID(as_uuid=True), ForeignKey("alerts.id"), primary_key=True),
    Column("event_id", UUID(as_uuid=True), ForeignKey("log_events.id"), primary_key=True),
)


class Alert(Base):
    """
    A triaged security finding produced by the detection rule engine
    (app/detection/). Distinct from LogEvent on purpose: LogEvent is every
    normalized record that was ingested; Alert is the much smaller set of
    things a rule decided actually deserve an analyst's attention.
    """

    __tablename__ = "alerts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_name = Column(String, nullable=False, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(Enum(Severity), nullable=False)
    status = Column(Enum(AlertStatus), nullable=False, default=AlertStatus.open)

    hostname = Column(String, nullable=True)
    username = Column(String, nullable=True)
    source_ip = Column(String, nullable=True)

    # The upload that triggered this alert. Nullable because an aggregate
    # rule (e.g. brute force) may fire based on events spread across
    # several uploads, with no single "originating" upload.
    upload_id = Column(UUID(as_uuid=True), ForeignKey("log_uploads.id"), nullable=True)

    # MITRE ATT&CK mapping, denormalized onto the alert at creation time
    # (rather than joined live from app/detection/mitre.py) so that if a
    # rule's mapping is ever corrected or a rule is renamed, historical
    # alerts keep the technique info they were actually tagged with.
    mitre_technique_id = Column(String, nullable=True, index=True)
    mitre_technique_name = Column(String, nullable=True)
    mitre_tactic = Column(String, nullable=True)
    mitre_url = Column(String, nullable=True)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    matched_events = relationship("LogEvent", secondary=alert_events)
