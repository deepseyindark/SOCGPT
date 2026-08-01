import re
from datetime import datetime

from .base import ParsedEvent

# Matches common syslog-style prefixes, e.g.:
# "2026-07-29 10:15:32 webserver01 sshd[1204]: Failed password for root"
LINE_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})\s+"
    r"(?P<hostname>\S+)\s+"
    r"(?P<process>[\w\-.]+)"
    r"(?:\[(?P<pid>\d+)\])?:\s*"
    r"(?P<message>.*)$"
)

TS_FORMATS = ["%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"]


def _parse_ts(value: str) -> datetime | None:
    for fmt in TS_FORMATS:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None


def parse_txt(content: bytes) -> list[ParsedEvent]:
    """Generic fallback for arbitrary text logs. Lines matching a
    syslog-like "timestamp host process: message" shape get structured
    fields; anything else is kept as a raw line so nothing is silently
    dropped."""
    text = content.decode("utf-8", errors="replace")
    events: list[ParsedEvent] = []

    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue

        match = LINE_PATTERN.match(line)
        if match:
            groups = match.groupdict()
            events.append(
                ParsedEvent(
                    timestamp=_parse_ts(groups["timestamp"]),
                    hostname=groups["hostname"],
                    process_name=groups["process"],
                    command_line=groups["message"],
                    raw=line,
                )
            )
        else:
            events.append(ParsedEvent(raw=line))

    return events
