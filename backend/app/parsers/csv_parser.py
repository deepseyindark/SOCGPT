import csv
import io

from .base import ParsedEvent, normalize_record


def parse_csv(content: bytes) -> list[ParsedEvent]:
    text = content.decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    return [normalize_record(row) for row in reader if row]
