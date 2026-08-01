"""
Single-event detection rules: each one looks at one LogEvent in isolation
and decides whether it, by itself, is worth an alert. Cross-event
correlation (e.g. "5 failed logins") lives in aggregate_rules.py instead.
"""

import re

from app.models import LogEvent, Severity

from .base import DetectionResult

ENCODED_POWERSHELL_PATTERN = re.compile(r"-enc(odedcommand)?\b", re.IGNORECASE)

# A handful of well-known credential-dumping tool/technique signatures.
# Deliberately not exhaustive — this is a portfolio-scale rule set, not a
# production detection library.
CREDENTIAL_DUMP_PATTERN = re.compile(
    r"mimikatz|sekurlsa|lsadump|procdump\S*lsass|comsvcs\.dll\S*minidump",
    re.IGNORECASE,
)

SUSPICIOUS_SERVICE_PATH_PATTERN = re.compile(
    r"\\(temp|appdata|programdata)\\", re.IGNORECASE
)

AUDIT_LOG_CLEARED_EVENT_ID = "1102"
NEW_SERVICE_EVENT_ID = "7045"


def detect_encoded_powershell(events: list[LogEvent]) -> list[DetectionResult]:
    results = []
    for e in events:
        proc = (e.process_name or "").lower()
        cmd = e.command_line or ""
        if "powershell" in proc and ENCODED_POWERSHELL_PATTERN.search(cmd):
            results.append(
                DetectionResult(
                    rule_name="encoded_powershell",
                    title="Obfuscated PowerShell execution",
                    description=(
                        f"PowerShell was launched with an encoded/obfuscated "
                        f"command on {e.hostname or 'an unknown host'}."
                    ),
                    severity=Severity.medium,
                    hostname=e.hostname,
                    username=e.username,
                    source_ip=e.source_ip,
                    matched_event_ids=[e.id],
                )
            )
    return results


def detect_credential_dumping(events: list[LogEvent]) -> list[DetectionResult]:
    results = []
    for e in events:
        # Check the raw record too, not just the normalized fields — some
        # formats carry the interesting detail (full command line, image
        # path) somewhere that didn't map onto process_name/command_line.
        haystack = f"{e.process_name or ''} {e.command_line or ''} {e.raw or ''}"
        if CREDENTIAL_DUMP_PATTERN.search(haystack):
            results.append(
                DetectionResult(
                    rule_name="credential_dumping",
                    title="Possible credential dumping tool execution",
                    description=(
                        f"Activity on {e.hostname or 'an unknown host'} matches "
                        f"known credential-dumping tool signatures (e.g. Mimikatz)."
                    ),
                    severity=Severity.critical,
                    hostname=e.hostname,
                    username=e.username,
                    source_ip=e.source_ip,
                    matched_event_ids=[e.id],
                )
            )
    return results


def detect_audit_log_cleared(events: list[LogEvent]) -> list[DetectionResult]:
    results = []
    for e in events:
        if e.event_id == AUDIT_LOG_CLEARED_EVENT_ID:
            results.append(
                DetectionResult(
                    rule_name="audit_log_cleared",
                    title="Security audit log was cleared",
                    description=(
                        f"The security event log on {e.hostname or 'an unknown host'} "
                        f"was cleared — a common anti-forensics step taken after "
                        f"an intrusion."
                    ),
                    severity=Severity.high,
                    hostname=e.hostname,
                    username=e.username,
                    source_ip=e.source_ip,
                    matched_event_ids=[e.id],
                )
            )
    return results


def detect_suspicious_service_install(events: list[LogEvent]) -> list[DetectionResult]:
    results = []
    for e in events:
        # The service binary path (ImagePath) isn't part of the common
        # normalized schema, so this checks the raw JSON-encoded record
        # rather than a dedicated column.
        if e.event_id == NEW_SERVICE_EVENT_ID and SUSPICIOUS_SERVICE_PATH_PATTERN.search(e.raw or ""):
            results.append(
                DetectionResult(
                    rule_name="suspicious_service_install",
                    title="Service installed from a suspicious path",
                    description=(
                        f"A new service was installed on {e.hostname or 'an unknown host'} "
                        f"with a binary path under Temp/AppData/ProgramData — unusual "
                        f"for legitimate services."
                    ),
                    severity=Severity.medium,
                    hostname=e.hostname,
                    username=e.username,
                    source_ip=e.source_ip,
                    matched_event_ids=[e.id],
                )
            )
    return results
