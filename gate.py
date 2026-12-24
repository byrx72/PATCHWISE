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
from engine.reports import KEY_FIELDS, LEVELS, finding_key, load_report, normalize, read_document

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


def describe(item, fixes=None):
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
    line = (f"{row['severity']} {row['advisory']} {row['package']} {row['version']} "
            f"in {row['target']} ({row['ecosystem']}) | {change}")
    if fixes is not None:
        info = fixes[finding_key(row)]
        fixed = info["fixed_version"]
        line += (f"\n   Fixed version: {fixed}. Review compatibility, test and rescan."
                 if fixed else "\n   No fixed version reported. Review the advisory and mitigations.")
        if info["reference"]:
            line += "\n   Reference: " + info["reference"]
    return line


def summary(analysis, evidence=None, fixes=None):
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
    if evidence:
        claims = evidence["supplied"]
        version = evidence["scanner_reported"]["candidate"]["version"]
        source = "matched supplied evidence" if claims else "fictional examples"
        if claims and not version:
            version = claims["candidate"]["version"] + " (supplied)"
        lines.insert(1, f"Trivy JSON v2 | scanner {version or 'unknown'} | "
                     f"Coverage: {source} | Targets: {len(evidence['processed'])}")
    ranked = prioritize(analysis.findings)
    if ranked:
        lines.append("\nPriority findings (up to 5):")
        for rank, item in enumerate(ranked[:5], 1):
            lines.append(f"{rank}. {describe(item, fixes)}")
        remaining = [item for item in ranked[5:] if item.block_reason]
        if remaining:
            lines.append("Other blocking findings:")
            lines.extend("- " + describe(item, fixes) for item in remaining)

    if blockers:
        lines.append("\nNext: Review blockers, test mitigations or compatible updates and rerun.")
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
    parser.add_argument("--trivy", action="store_true", help="Read Trivy npm and pip reports")
    parser.add_argument("--coverage", type=Path, help="Evidence JSON for external Trivy reports")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--summary", action="store_true", help="Show counts, priorities and next actions")
    output.add_argument("--details", action="store_true", help="Include ranked findings in JSON")
    args = parser.parse_args()
    try:
        policy = load_policy(args.policy)
        evidence = fixes = None
        if args.trivy:
            from trivy_adapter import load_pair
            base, candidate, evidence, fixes = load_pair(args.baseline, args.candidate, args.coverage)
        else:
            if args.coverage:
                raise ValueError("--coverage requires --trivy")
            base, candidate = load_report(args.baseline), load_report(args.candidate)
        analysis = analyze(base, candidate, policy)
    except (ValueError, OSError, RecursionError) as error:
        message = "Cannot read report" if isinstance(error, OSError) else str(error)
        print(json.dumps({"decision": "ERROR", "reason": message}), file=sys.stderr)
        return 2
    if args.summary:
        # Preserve the exit code when a redirected Windows console cannot encode a name.
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(errors="backslashreplace")
        print(summary(analysis, evidence, fixes))
    else:
        result = analysis.as_result()
        if args.details:
            result["priority"] = [
                dict(item.row, change=item.change, previous_severity=item.previous_severity,
                     warning=item.warning, block_reason=item.block_reason)
                for item in prioritize(analysis.findings)
            ]
            if evidence:
                result["coverage"] = evidence
                for row in result["priority"]:
                    row.update(fixes[finding_key(row)])
        print(json.dumps(result, indent=2))
    return 1 if analysis.decision == "BLOCK" else 0


if __name__ == "__main__":
    sys.exit(main())
