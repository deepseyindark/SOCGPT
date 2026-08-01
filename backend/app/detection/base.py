"""Shared type every detection rule produces. The engine (engine.py) turns
these into persisted Alert rows — rules themselves never touch the DB
directly for writes, only reads, which keeps them easy to unit test."""

import uuid
from dataclasses import dataclass

from app.models import Severity


@dataclass
class DetectionResult:
    rule_name: str
    title: str
    description: str
    severity: Severity
    hostname: str | None
    username: str | None
    source_ip: str | None
    matched_event_ids: list[uuid.UUID]
