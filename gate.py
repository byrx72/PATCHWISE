"""Compare two local reports. No scanner or network access is needed."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from engine.comparison import analyze
from engine.policy import DEFAULT_POLICY, load_policy
from engine.prioritization import prioritize
# Preserve the report helpers imported by earlier callers of gate.py.
from engine.reports import KEY_FIELDS, LEVELS, load_report, normalize, read_document

REASONS = {
    "new": "new finding in blocking group",
    "escalated": "crossed blocking threshold",
    "increased_within_group": "severity increased within blocking group",
}


def compare(base, candidate, policy=None):
    """Return the original JSON structure for the dashboard and library callers."""
    if policy is None:
        policy = load_policy()
    return analyze(base, candidate, policy).as_result()


def describe(item):
    row = item.row
    change = item.change
    if change in ("increased", "decreased"):
        change += f" from {item.previous_severity}"
    elif change == "unchanged":
        change = "severity unchanged"
    if item.block_reason:
        change += " | BLOCK: " + REASONS[item.block_reason]
    elif item.warning:
        change += " | warning"
    return (f"{row['severity']} {row['advisory']} {row['package']} {row['version']} "
            f"in {row['target']} ({row['ecosystem']}) | {change}")


def summary(analysis):
    counts = Counter(item.change for item in analysis.findings)
    total = len(analysis.findings)
    absent = len(analysis.no_longer_reported)
    blockers = sum(item.block_reason is not None for item in analysis.findings)
    warnings = sum(item.warning for item in analysis.findings)
    lines = [
        "PATCHWISE SECURITY ANALYSIS",
        f"Decision: {analysis.decision}",
        f"Total unique candidate findings: {total}",
        f"New: {counts['new']} | Existing: {total - counts['new']}",
        f"  Severity increases: {counts['increased']} | Severity decreases: {counts['decreased']} "
        f"| Unchanged severity: {counts['unchanged']}",
        f"No longer reported: {absent}",
        f"Policy blockers: {blockers} | Warnings: {warnings}",
    ]
    ranked = prioritize(analysis.findings)
    if ranked:
        lines.append("\nPriority findings (up to 5):")
        for rank, item in enumerate(ranked[:5], 1):
            lines.append(f"{rank}. {describe(item)}")
        remaining = [item for item in ranked[5:] if item.block_reason]
        if remaining:
            lines.append("Other blocking findings:")
            lines.extend("- " + describe(item) for item in remaining)

    if blockers:
        lines.append("\nNext: Review blocking advisories, update affected dependencies and rerun.")
    elif total:
        lines.append("\nNext: Review remaining findings in priority order and assign follow-up.")
    else:
        lines.append("\nNext: Confirm scan coverage before release.")
    if absent:
        lines.append("Verify coverage and remediation for findings no longer reported.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--policy", type=Path, default=DEFAULT_POLICY, help="Use a complete JSON policy")
    parser.add_argument("--trivy", action="store_true", help="Read the supported Trivy npm format")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--summary", action="store_true", help="Show counts, priorities and next actions")
    output.add_argument("--details", action="store_true", help="Include ranked findings in JSON")
    args = parser.parse_args()
    try:
        policy = load_policy(args.policy)
        loader = load_report
        if args.trivy:
            from trivy_adapter import load_trivy
            loader = load_trivy
        analysis = analyze(loader(args.baseline), loader(args.candidate), policy)
    except (ValueError, OSError, RecursionError) as error:
        message = "Cannot read report" if isinstance(error, OSError) else str(error)
        print(json.dumps({"decision": "ERROR", "reason": message}), file=sys.stderr)
        return 2
    if args.summary:
        # Preserve the exit code when a redirected Windows console cannot encode a name.
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(errors="backslashreplace")
        print(summary(analysis))
    else:
        result = analysis.as_result()
        if args.details:
            result["priority"] = [
                dict(item.row, change=item.change, previous_severity=item.previous_severity,
                     warning=item.warning, block_reason=item.block_reason)
                for item in prioritize(analysis.findings)
            ]
        print(json.dumps(result, indent=2))
    return 1 if analysis.decision == "BLOCK" else 0


if __name__ == "__main__":
    sys.exit(main())
