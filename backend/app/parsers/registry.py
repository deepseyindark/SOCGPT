import os

from app.models import LogType

from .csv_parser import parse_csv
from .json_parser import parse_json
from .txt_parser import parse_txt
from .evtx_parser import parse_evtx

# Sysmon is routed to the EVTX parser because Sysmon logs are, under the
# hood, still Windows Event Log entries (from the
# "Microsoft-Windows-Sysmon" provider) — same binary format, same parser.
# If someone exports Sysmon data as CSV/JSON instead, they should pick
# that log type explicitly and it'll go through the CSV/JSON parser.
PARSERS = {
    LogType.csv: parse_csv,
    LogType.json: parse_json,
    LogType.cloudtrail: parse_json,
    LogType.azure: parse_json,
    LogType.txt: parse_txt,
    LogType.windows_evtx: parse_evtx,
    LogType.sysmon: parse_evtx,
}

EXTENSION_TO_LOG_TYPE = {
    ".csv": LogType.csv,
    ".json": LogType.json,
    ".txt": LogType.txt,
    ".log": LogType.txt,
    ".evtx": LogType.windows_evtx,
}


def detect_log_type(filename: str) -> LogType | None:
    ext = os.path.splitext(filename)[1].lower()
    return EXTENSION_TO_LOG_TYPE.get(ext)


def get_parser(log_type: LogType):
    return PARSERS.get(log_type)
