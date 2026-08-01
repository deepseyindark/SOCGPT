import json

from .base import ParsedEvent, normalize_record


def _extract_records(data) -> list[dict]:
    """Handles plain arrays, single objects, CloudTrail's
    {"Records": [...]}, and Azure's {"records": [...]} shapes."""
    if isinstance(data, list):
        return [r for r in data if isinstance(r, dict)]
    if isinstance(data, dict):
        for key in ("Records", "records", "events", "Events"):
            if key in data and isinstance(data[key], list):
                return [r for r in data[key] if isinstance(r, dict)]
        return [data]
    return []


def parse_json(content: bytes) -> list[ParsedEvent]:
    text = content.decode("utf-8", errors="replace").strip()

    # Try standard JSON first (array, or a CloudTrail/Azure-style wrapper object)
    try:
        data = json.loads(text)
        records = _extract_records(data)
        if records:
            return [normalize_record(r) for r in records]
    except json.JSONDecodeError:
        pass

    # Fall back to JSON Lines — one JSON object per line
    events: list[ParsedEvent] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(record, dict):
            events.append(normalize_record(record))
    return events
