"""Validate a complete release policy and explain each blocking decision."""

from dataclasses import dataclass
from pathlib import Path

from .reports import LEVELS, read_document

DEFAULT_POLICY = Path(__file__).resolve().parents[1] / "config" / "policy.json"
SWITCHES = ("block_new", "block_threshold_crossings", "block_increases_within_group")


@dataclass(frozen=True)
class Policy:
    blocking_severities: frozenset[str]
    warning_severities: frozenset[str]
    block_new: bool
    block_threshold_crossings: bool
    block_increases_within_group: bool

    def block_reason(self, previous, current, change):
        if current not in self.blocking_severities:
            return None
        if change == "new":
            return "new" if self.block_new else None
        if change != "increased":
            return None
        if previous not in self.blocking_severities:
            return "escalated" if self.block_threshold_crossings else None
        return "increased_within_group" if self.block_increases_within_group else None


def severity_set(doc, field):
    values = doc[field]
    if not isinstance(values, list) or any(value not in LEVELS for value in values):
        raise ValueError(f"Policy {field} must be a list of LOW, MEDIUM, HIGH or CRITICAL")
    if len(set(values)) != len(values):
        raise ValueError(f"Policy {field} contains duplicate levels")
    return frozenset(values)


def load_policy(path=DEFAULT_POLICY):
    try:
        doc = read_document(path)
    except OSError as error:
        raise ValueError("Cannot read policy file") from error
    except (ValueError, RecursionError) as error:
        raise ValueError("Invalid policy JSON. Check encoding, size and duplicate fields.") from error

    fields = {"blocking_severities", "warning_severities", *SWITCHES}
    if not isinstance(doc, dict) or set(doc) != fields:
        raise ValueError("Policy requires exactly these fields: " + ", ".join(sorted(fields)))
    for field in SWITCHES:
        if not isinstance(doc[field], bool):
            raise ValueError(f"Policy {field} must be true or false")

    blocking = severity_set(doc, "blocking_severities")
    warnings = severity_set(doc, "warning_severities")
    if not blocking or blocking != set(LEVELS[-len(blocking):]):
        raise ValueError("Policy blocking_severities must include a threshold and all higher levels")
    if blocking & warnings:
        raise ValueError("Policy warning and blocking levels must be separate")
    return Policy(blocking, warnings, **{name: doc[name] for name in SWITCHES})
