"""
Detection rules that need to correlate multiple events, rather than
judging one event in isolation. These need a DB session because the
correlation window can span events outside the current upload.
"""

from datetime import timedelta

from sqlalchemy.orm import Session

from app.models import LogEvent, Severity

from .base import DetectionResult

FAILED_LOGON_EVENT_ID = "4625"
BRUTE_FORCE_THRESHOLD = 5
BRUTE_FORCE_WINDOW_MINUTES = 10


def detect_brute_force_logins(db: Session, new_event_ids: list) -> list[DetectionResult]:
    """
    For each newly-ingested failed-logon event, checks whether the same
    (hostname, username) pair has hit the failed-logon threshold within a
    rolling time window — across ALL ingested data, not just the current
    upload, since a brute-force attempt can span multiple log files.
    """
    new_failed_logons = (
        db.query(LogEvent)
        .filter(LogEvent.id.in_(new_event_ids))
        .filter(LogEvent.event_id == FAILED_LOGON_EVENT_ID)
        .all()
    )

    results: list[DetectionResult] = []
    seen_keys = set()

    for anchor in new_failed_logons:
        key = (anchor.hostname, anchor.username)
        if key in seen_keys or anchor.timestamp is None:
            continue

        window_start = anchor.timestamp - timedelta(minutes=BRUTE_FORCE_WINDOW_MINUTES)
        window_end = anchor.timestamp + timedelta(minutes=BRUTE_FORCE_WINDOW_MINUTES)

        query = db.query(LogEvent).filter(
            LogEvent.event_id == FAILED_LOGON_EVENT_ID,
            LogEvent.timestamp >= window_start,
            LogEvent.timestamp <= window_end,
        )
        if anchor.hostname is not None:
            query = query.filter(LogEvent.hostname == anchor.hostname)
        if anchor.username is not None:
            query = query.filter(LogEvent.username == anchor.username)

        matches = query.all()
        if len(matches) >= BRUTE_FORCE_THRESHOLD:
            seen_keys.add(key)
            results.append(
                DetectionResult(
                    rule_name="brute_force_login",
                    title="Possible brute-force login attempts",
                    description=(
                        f"{len(matches)} failed login attempts for "
                        f"{anchor.username or 'an unknown account'} on "
                        f"{anchor.hostname or 'an unknown host'} within "
                        f"{BRUTE_FORCE_WINDOW_MINUTES} minutes."
                    ),
                    severity=Severity.high,
                    hostname=anchor.hostname,
                    username=anchor.username,
                    source_ip=anchor.source_ip,
                    matched_event_ids=[m.id for m in matches],
                )
            )

    return results
