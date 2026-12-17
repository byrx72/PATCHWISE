"""Compare two local teaching reports. No scanner or network access is needed."""

import argparse
import json
from pathlib import Path
import sys

LEVELS = ("LOW", "MEDIUM", "HIGH", "CRITICAL")
BLOCKING = {"HIGH", "CRITICAL"}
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


def read_document(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(1_000_001)
    if len(raw) > 1_000_000:
        raise ValueError("Report exceeds the 1 MB demo limit")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)


def load_report(path):
    return normalize(read_document(path))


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
        key = tuple(row[field] for field in KEY_FIELDS)
        if key in index and index[key] != row:
            raise ValueError(f"Conflicting versions or severities in row {number}")
        index[key] = row
    return report["scope"], index


def compare(base, candidate):
    """A previously known advisory can cross the blocking threshold."""
    old_scope, old = base
    new_scope, new = candidate
    if old_scope != new_scope:
        raise ValueError("Reports cover different scopes")
    added = new.keys() - old.keys()
    removed = old.keys() - new.keys()
    shared = old.keys() & new.keys()
    escalated = {key for key in shared
                 if old[key]["severity"] not in BLOCKING
                 and new[key]["severity"] in BLOCKING}
    blockers = {key for key in added if new[key]["severity"] in BLOCKING} | escalated
    return {
        "decision": "BLOCK" if blockers else "PASS",
        "new": [new[k] for k in sorted(added)],
        "existing": [new[k] for k in sorted(shared)],
        "no_longer_reported": [old[k] for k in sorted(removed)],
        "blockers": [dict(new[k], reason="new" if k in added else "escalated")
                     for k in sorted(blockers)],
    }


def summary(result):
    lines = [f"{result['decision']} | new {len(result['new'])} | existing {len(result['existing'])} "
             f"| no longer reported {len(result['no_longer_reported'])} | blockers {len(result['blockers'])}"]
    for row in result["blockers"]:
        lines.append(f"  {row['severity']} {row['advisory']} {row['package']} "
                     f"{row['version']} in {row['target']} ({row['reason']})")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--summary", action="store_true", help="Print a short text report")
    parser.add_argument("--trivy", action="store_true", help="Read the supported Trivy npm format")
    args = parser.parse_args()
    try:
        loader = load_report
        if args.trivy:
            from trivy_adapter import load_trivy
            loader = load_trivy
        result = compare(loader(args.baseline), loader(args.candidate))
    except (ValueError, OSError, RecursionError) as error:
        message = "Cannot read report" if isinstance(error, OSError) else str(error)
        print(json.dumps({"decision": "ERROR", "reason": message}), file=sys.stderr)
        return 2
    print(summary(result) if args.summary else json.dumps(result, indent=2))
    return 1 if result["blockers"] else 0


if __name__ == "__main__":
    sys.exit(main())
