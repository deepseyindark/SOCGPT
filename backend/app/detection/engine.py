"""
Runs every registered detection rule against a batch of newly-ingested
events and persists any matches as Alert rows.

Called once, right after a LogUpload finishes ingesting (see
app/routers/logs.py::process_upload). Detection failures are isolated
from ingestion: if a rule throws, the upload itself still stays
"completed" — only the detection pass is considered best-effort.
"""

import uuid

from sqlalchemy.orm import Session

from app.models import Alert, AlertStatus, LogEvent, Severity

from .aggregate_rules import detect_brute_force_logins
from .base import DetectionResult
from .mitre import get_technique
from .pattern_rules import (
    detect_audit_log_cleared,
    detect_credential_dumping,
    detect_encoded_powershell,
    detect_suspicious_service_install,
)

SEVERITY_RANK = {
    Severity.info: 0,
    Severity.low: 1,
    Severity.medium: 2,
    Severity.high: 3,
    Severity.critical: 4,
}


def run_detection(db: Session, upload_id: uuid.UUID, new_event_ids: list[uuid.UUID]) -> int:
    """Returns the number of new alerts created."""
    new_events = db.query(LogEvent).filter(LogEvent.id.in_(new_event_ids)).all()

    results: list[DetectionResult] = []
    results += detect_encoded_powershell(new_events)
    results += detect_credential_dumping(new_events)
    results += detect_audit_log_cleared(new_events)
    results += detect_suspicious_service_install(new_events)
    results += detect_brute_force_logins(db, new_event_ids)

    created = 0
    for result in results:
        if _has_open_duplicate(db, result):
            continue

        alert = Alert(
            rule_name=result.rule_name,
            title=result.title,
            description=result.description,
            severity=result.severity,
            status=AlertStatus.open,
            hostname=result.hostname,
            username=result.username,
            source_ip=result.source_ip,
            upload_id=upload_id,
        )

        technique = get_technique(result.rule_name)
        if technique is not None:
            alert.mitre_technique_id = technique.technique_id
            alert.mitre_technique_name = technique.name
            alert.mitre_tactic = technique.tactic
            alert.mitre_url = technique.url

        db.add(alert)
        db.flush()  # populate alert.id before linking matched events

        matched = db.query(LogEvent).filter(LogEvent.id.in_(result.matched_event_ids)).all()
        alert.matched_events.extend(matched)

        # Bump each matched event's own severity too, so the per-upload
        # events table (Phase 2 UI) isn't stuck showing "info" for things
        # that turned out to matter. Only ever raises severity, never lowers it,
        # in case an event is later matched by a second, less severe rule.
        for event in matched:
            if SEVERITY_RANK[result.severity] > SEVERITY_RANK[event.severity]:
                event.severity = result.severity

        created += 1

    db.commit()
    return created


def _has_open_duplicate(db: Session, result: DetectionResult) -> bool:
    """Avoid re-alerting on the same rule + host + user while an existing
    alert for that combination is still open."""
    existing = (
        db.query(Alert)
        .filter(
            Alert.rule_name == result.rule_name,
            Alert.hostname == result.hostname,
            Alert.username == result.username,
            Alert.status == AlertStatus.open,
        )
        .first()
    )
    return existing is not None
