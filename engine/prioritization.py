"""Review order uses report evidence only. Policy has no influence on rank."""

from .reports import LEVELS, finding_key

CHANGE_ORDER = {"new": 0, "increased": 1, "unchanged": 2, "decreased": 2}


def priority_key(item):
    return (-LEVELS.index(item.row["severity"]), CHANGE_ORDER[item.change], finding_key(item.row))


def prioritize(findings):
    return sorted(findings, key=priority_key)
