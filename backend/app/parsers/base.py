"""
Shared building blocks for every log format parser.

Every parser (csv, json, txt, evtx) produces a list of ParsedEvent objects.
The router then converts those into LogEvent database rows. Keeping this
normalization logic here — instead of duplicated per parser — means adding
a new format later only means writing one function that returns
list[ParsedEvent].
"""

import json
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class ParsedEvent:
    timestamp: datetime | None = None
    hostname: str | None = None
    username: str | None = None
    source_ip: str | None = None
    process_name: str | None = None
    command_line: str | None = None
    event_id: str | None = None
    event_description: str | None = None
    raw: Any = field(default_factory=dict)


# Known Windows Security/Sysmon event IDs, used only to attach a human-
# readable label at ingestion time. This is NOT threat detection — no
# severity is assigned from this table. Phase 3 (Threat Detection) owns
# severity scoring and rules.
WINDOWS_EVENT_DESCRIPTIONS: dict[str, str] = {
    "4624": "An account was successfully logged on",
    "4625": "An account failed to log on",
    "4648": "A logon was attempted using explicit credentials",
    "4688": "A new process has been created",
    "4104": "PowerShell script block logged",
    "4720": "A user account was created",
    "4732": "A member was added to a security-enabled local group",
    "7045": "A new service was installed on the system",
    "1102": "The audit log was cleared",
    "1": "Sysmon: Process creation",
    "3": "Sysmon: Network connection",
    "7": "Sysmon: Image/DLL loaded",
    "11": "Sysmon: File created",
    "22": "Sysmon: DNS query",
}


def describe_event_id(event_id: str | None) -> str | None:
    if event_id is None:
        return None
    return WINDOWS_EVENT_DESCRIPTIONS.get(str(event_id))


# Alias table so differently-shaped CSV/JSON exports (Azure, CloudTrail,
# generic SIEM exports, ad-hoc analyst spreadsheets) all normalize onto the
# same canonical fields. Matching is case-insensitive.
FIELD_ALIASES: dict[str, list[str]] = {
    "timestamp": ["timestamp", "time", "eventtime", "@timestamp", "timecreated", "creationtime", "eventtimestamp"],
    "hostname": ["hostname", "host", "computer", "resourceid", "hostname_", "dvchost"],
    "username": ["username", "user", "useridentity", "account", "accountname", "callerprincipalname", "subjectusername"],
    "source_ip": ["source_ip", "ip", "sourceip", "sourceipaddress", "calleripaddress", "src_ip", "clientip", "ipaddress"],
    "process_name": ["process", "process_name", "processname", "image", "newprocessname"],
    "command_line": ["command", "command_line", "commandline", "cmd"],
    "event_id": ["event_id", "eventid", "eventname", "id"],
}


def _lower_keys(d: dict) -> dict:
    return {str(k).lower(): v for k, v in d.items()}


def normalize_record(record: dict) -> ParsedEvent:
    """Best-effort mapping of an arbitrary flat dict onto ParsedEvent.
    Unmatched keys aren't lost — the whole original record is kept in `raw`."""
    lowered = _lower_keys(record)

    def find(field_name: str):
        for alias in FIELD_ALIASES[field_name]:
            if alias in lowered:
                return lowered[alias]
        return None

    ts_raw = find("timestamp")
    timestamp = _try_parse_timestamp(ts_raw) if ts_raw is not None else None

    event_id = find("event_id")
    event_id = str(event_id) if event_id is not None else None

    return ParsedEvent(
        timestamp=timestamp,
        hostname=_stringify(find("hostname")),
        username=_extract_username(find("username")),
        source_ip=_stringify(find("source_ip")),
        process_name=_stringify(find("process_name")),
        command_line=_stringify(find("command_line")),
        event_id=event_id,
        event_description=describe_event_id(event_id),
        raw=record,
    )


def _extract_username(value):
    """Some sources (CloudTrail's userIdentity, Azure's caller info) put the
    username inside a nested object instead of a plain string. Pull the
    actual name out instead of stringifying the whole nested object."""
    if isinstance(value, dict):
        for key in ("userName", "username", "principalId", "arn", "type"):
            if key in value and value[key]:
                return str(value[key])
        return _stringify(value)
    return _stringify(value)


def _stringify(value):
    if value is None:
        return None
    if isinstance(value, (dict, list)):
        return json.dumps(value)
    return str(value)


def _try_parse_timestamp(value) -> datetime | None:
    if isinstance(value, (int, float)):
        try:
            # Heuristic: treat large numbers as milliseconds, not seconds
            if value > 10**12:
                return datetime.utcfromtimestamp(value / 1000)
            return datetime.utcfromtimestamp(value)
        except (ValueError, OSError, OverflowError):
            return None

    if not isinstance(value, str):
        return None

    candidates = [
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S.%f%z",
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%d %H:%M:%S",
        "%m/%d/%Y %H:%M:%S",
    ]
    for fmt in candidates:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None
