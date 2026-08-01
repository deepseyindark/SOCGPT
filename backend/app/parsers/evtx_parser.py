import os
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime

import Evtx.Evtx as evtx

from .base import ParsedEvent, describe_event_id

NS = {"e": "http://schemas.microsoft.com/win/2004/08/events/event"}


def _text(el, path):
    found = el.find(path, NS) if el is not None else None
    return found.text if found is not None else None


def _attr(el, path, attr):
    found = el.find(path, NS) if el is not None else None
    return found.get(attr) if found is not None else None


def _parse_system_time(raw: str | None) -> datetime | None:
    """python-evtx renders TimeCreated's SystemTime attribute like
    "2021-01-26 13:21:13.237480+00:00" (space-separated, with a UTC offset,
    not the "T"-separated ISO form you'd assume from the raw EVTX spec)."""
    if not raw:
        return None
    # Strip a trailing timezone offset like "+00:00" if present
    cleaned = raw.split("+")[0].strip()
    # Drop fractional seconds
    cleaned = cleaned.split(".")[0]
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(cleaned, fmt)
        except ValueError:
            continue
    return None


def _parse_record_xml(xml_str: str) -> ParsedEvent:
    root = ET.fromstring(xml_str)
    system = root.find("e:System", NS)

    event_id = _text(system, "e:EventID")
    computer = _text(system, "e:Computer")
    time_created_raw = _attr(system, "e:TimeCreated", "SystemTime")

    timestamp = _parse_system_time(time_created_raw)

    # EventData/UserData holds the interesting per-event fields (Image,
    # CommandLine, TargetUserName, IpAddress, etc.) — names vary by event
    # source, so everything is captured into a dict for both structured
    # use and the `raw` field.
    data_fields: dict[str, str | None] = {}
    for container_tag in ("e:EventData", "e:UserData"):
        container = root.find(container_tag, NS)
        if container is None:
            continue
        for data_el in container.iter():
            name = data_el.get("Name")
            if name:
                data_fields[name] = data_el.text

    username = (
        data_fields.get("TargetUserName")
        or data_fields.get("SubjectUserName")
        or data_fields.get("User")
    )
    source_ip = data_fields.get("IpAddress") or data_fields.get("SourceIp")
    process_name = (
        data_fields.get("Image")
        or data_fields.get("ProcessName")
        or data_fields.get("NewProcessName")
    )
    command_line = data_fields.get("CommandLine")

    return ParsedEvent(
        timestamp=timestamp,
        hostname=computer,
        username=username,
        source_ip=source_ip,
        process_name=process_name,
        command_line=command_line,
        event_id=event_id,
        event_description=describe_event_id(event_id),
        raw=data_fields or {"EventID": event_id, "Computer": computer},
    )


def parse_evtx(content: bytes) -> list[ParsedEvent]:
    """python-evtx only reads from a filename, not from bytes in memory,
    so the uploaded content is written to a short-lived temp file first."""
    events: list[ParsedEvent] = []

    with tempfile.NamedTemporaryFile(suffix=".evtx", delete=False) as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        with evtx.Evtx(tmp_path) as log:
            for record in log.records():
                try:
                    events.append(_parse_record_xml(record.xml()))
                except ET.ParseError:
                    continue
    finally:
        os.unlink(tmp_path)

    return events
