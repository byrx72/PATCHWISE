"""Read bounded JSON documents and index validated findings by identity."""

import json
from pathlib import Path

LEVELS = ("LOW", "MEDIUM", "HIGH", "CRITICAL")
KEY_FIELDS = ("target", "ecosystem", "package", "advisory")
FIELDS = {*KEY_FIELDS, "severity", "version"}


def unique_fields(pairs):
    """Catch accidental repeated JSON keys before a value can be overwritten."""
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError("Duplicate JSON field")
        result[name] = value
    return result


def valid_text(value):
    return (isinstance(value, str) and 0 < len(value) <= 200
            and value.isprintable() and value == value.strip())


def read_bytes(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(1_000_001)
    if len(raw) > 1_000_000:
        raise ValueError("Report exceeds the 1 MB demo limit")
    return raw


def read_document(path):
    return parse_document(read_bytes(path))


def reject_constant(value):
    # Python accepts NaN and signed infinities by default, even in unused metadata.
    raise ValueError("Invalid JSON number")


def parse_document(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields,
                      parse_constant=reject_constant)


def load_report(path):
    return normalize(read_document(path))


def finding_key(row):
    return tuple(row[field] for field in KEY_FIELDS)


def normalize(report):
    if not isinstance(report, dict) or set(report) != {"scope", "findings"}:
        raise ValueError("Expected scope and findings")
    if not valid_text(report["scope"]) or not isinstance(report["findings"], list):
        raise ValueError("Expected a scope string and a findings list")
    index = {}
    for number, row in enumerate(report["findings"], 1):
        if (not isinstance(row, dict) or set(row) != FIELDS
                or not all(map(valid_text, row.values()))
                or row["severity"] not in LEVELS):
            raise ValueError(f"Invalid finding in row {number}")
        key = finding_key(row)
        if key in index and index[key] != row:
            raise ValueError(f"Conflicting versions or severities in row {number}")
        index[key] = row
    return report["scope"], index
