"""Classify findings independently of the release decision."""

from dataclasses import dataclass
from typing import NamedTuple

from .policy import Policy
from .reports import LEVELS


class Finding(NamedTuple):
    row: dict
    previous_severity: str | None
    change: str
    block_reason: str | None
    warning: bool


@dataclass
class Analysis:
    findings: list[Finding]
    no_longer_reported: list[dict]

    @property
    def decision(self):
        return "BLOCK" if any(item.block_reason for item in self.findings) else "PASS"

    def as_result(self):
        """Keep the original JSON schema and identity order for dashboard history."""
        return {
            "decision": self.decision,
            "new": [item.row for item in self.findings if item.change == "new"],
            "existing": [item.row for item in self.findings if item.change != "new"],
            "no_longer_reported": self.no_longer_reported,
            "blockers": [dict(item.row, reason=item.block_reason)
                         for item in self.findings if item.block_reason],
        }


def severity_change(previous, current):
    if previous is None:
        return "new"
    if previous == current:
        return "unchanged"
    return "increased" if LEVELS.index(current) > LEVELS.index(previous) else "decreased"


def analyze(base, candidate, policy: Policy) -> Analysis:
    old_scope, old = base
    new_scope, new = candidate
    if old_scope != new_scope:
        raise ValueError("Reports cover different scopes")
    findings = []
    for key in sorted(new):
        baseline = old.get(key)
        previous = baseline["severity"] if baseline is not None else None
        row = new[key]
        current = row["severity"]
        change = severity_change(previous, current)
        findings.append(Finding(
            row=row,
            previous_severity=previous,
            change=change,
            block_reason=policy.block_reason(previous, current, change),
            warning=current in policy.warning_severities,
        ))
    absent = [old[key] for key in sorted(old.keys() - new.keys())]
    return Analysis(findings, absent)
