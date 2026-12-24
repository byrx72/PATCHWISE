import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from engine.comparison import analyze
from engine.policy import DEFAULT_POLICY, load_policy
from engine.prioritization import prioritize
from gate import compare, normalize, summary

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


def finding(severity, advisory="DEMO-001"):
    return dict(target="api/requirements.txt", ecosystem="pip", package="demo-calendar",
                version="1.0", advisory=advisory, severity=severity)


def report(*rows):
    return normalize({"scope": "demo", "findings": list(rows)})


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.policy = load_policy()

    def test_severity_changes_and_threshold_are_independent(self):
        cases = [
            ("LOW", "MEDIUM", "increased", None),
            ("LOW", "HIGH", "increased", "escalated"),
            ("MEDIUM", "HIGH", "increased", "escalated"),
            ("MEDIUM", "CRITICAL", "increased", "escalated"),
            ("HIGH", "CRITICAL", "increased", None),
            ("CRITICAL", "HIGH", "decreased", None),
            ("CRITICAL", "MEDIUM", "decreased", None),
            ("HIGH", "LOW", "decreased", None),
            ("CRITICAL", "CRITICAL", "unchanged", None),
        ]
        for before, after, change, reason in cases:
            with self.subTest(before=before, after=after):
                analysis = analyze(report(finding(before)), report(finding(after)), self.policy)
                item, = analysis.findings
                self.assertEqual((item.previous_severity, item.change), (before, change))
                self.assertEqual(item.block_reason, reason)
                self.assertEqual(item.warning, after == "MEDIUM")
                self.assertEqual(analysis.decision, "BLOCK" if reason else "PASS")

    def test_empty_baseline_and_duplicate_new_critical(self):
        row = finding("CRITICAL")
        result = compare(report(), report(row, row))
        self.assertEqual(result, {
            "decision": "BLOCK", "new": [row], "existing": [], "no_longer_reported": [],
            "blockers": [dict(row, reason="new")],
        })

    def test_empty_candidate_excludes_absent_from_priority(self):
        row = finding("HIGH")
        analysis = analyze(report(row), report(), self.policy)
        self.assertEqual(analysis.no_longer_reported, [row])
        self.assertEqual(analysis.findings, [])
        self.assertEqual(analysis.decision, "PASS")
        self.assertIn("Verify coverage", summary(analysis))

    def test_conflicting_severities_cannot_replace_each_other(self):
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            report(finding("HIGH"), finding("LOW"))

    def test_priority_and_result_do_not_depend_on_input_order(self):
        base = report(finding("HIGH", "A"), finding("MEDIUM", "B"), finding("CRITICAL", "C"))
        rows = [finding("HIGH", name) for name in "ABCDE"] + [finding("CRITICAL", "F")]
        first = analyze(base, report(*rows), self.policy)
        second = analyze(base, report(*reversed(rows)), self.policy)
        # F ranks highest by severity. D and E are new, B increased, A and C tie.
        self.assertEqual([item.row["advisory"] for item in prioritize(first.findings)],
                         ["F", "D", "E", "B", "A", "C"])
        self.assertEqual(json.dumps(first.as_result()), json.dumps(second.as_result()))
        self.assertEqual(summary(first), summary(second))

    def test_summary_keeps_blocker_below_top_five(self):
        known = [finding("CRITICAL", f"DEMO-{i}") for i in range(5)]
        analysis = analyze(report(*known), report(*known, finding("HIGH", "DEMO-NEW")), self.policy)
        text = summary(analysis)
        self.assertIn("Total unique candidate findings: 6", text)
        self.assertIn("Policy blockers: 1", text)
        self.assertEqual(text.count("DEMO-NEW"), 1)
        self.assertIn("BLOCK: new finding", text)


class PolicyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "policy.json"
        self.default = json.loads(DEFAULT_POLICY.read_text(encoding="utf-8"))

    def policy(self, **changes):
        self.path.write_text(json.dumps(dict(self.default, **changes)), encoding="utf-8")
        return load_policy(self.path)

    def test_invalid_policy_fields(self):
        for changes in ({"block_new": 1}, {"block_threshold_crossings": "false"},
                        {"block_increases_within_group": None}, {"typo": True},
                        {"blocking_severities": ["UNKNOWN"]}, {"blocking_severities": []},
                        {"blocking_severities": ["HIGH"]}, {"warning_severities": "LOW"},
                        {"warning_severities": ["LOW", "LOW"]}, {"warning_severities": ["HIGH"]},
                        {"warning_severities": [{}]}):
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, "Policy"):
                self.policy(**changes)

    def test_new_and_crossing_switches_are_independent(self):
        base = report(finding("LOW"))
        candidate = report(finding("HIGH"), finding("CRITICAL", "DEMO-002"))
        for switch, expected in (("block_new", "escalated"), ("block_threshold_crossings", "new")):
            with self.subTest(switch=switch):
                result = compare(base, candidate, self.policy(**{switch: False}))
                self.assertEqual([row["reason"] for row in result["blockers"]], [expected])

    def test_custom_threshold_and_warning_levels(self):
        policy = self.policy(blocking_severities=["CRITICAL"], warning_severities=["HIGH"])
        analysis = analyze(report(finding("LOW")), report(finding("HIGH")), policy)
        self.assertTrue(analysis.findings[0].warning)
        self.assertEqual(analysis.decision, "PASS")
        critical = analyze(report(finding("HIGH")), report(finding("CRITICAL")), policy)
        self.assertEqual(critical.findings[0].block_reason, "escalated")

    def test_strict_policy_ignores_unchanged_and_reduced_severity(self):
        strict = load_policy(ROOT / "config" / "strict.json")
        baseline = report(finding("CRITICAL"), finding("CRITICAL", "DEMO-002"))
        for candidate in (baseline, report(finding("HIGH"), finding("CRITICAL", "DEMO-002"))):
            with self.subTest(candidate=candidate):
                self.assertEqual(compare(baseline, candidate, strict)["decision"], "PASS")

    def run_gate(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "gate.py"), EXAMPLES / "pull-request.json",
                               EXAMPLES / "severity-changes.json", *args], cwd=self.path.parent,
                              text=True, capture_output=True, timeout=10)

    def test_invalid_explicit_policy_never_falls_back(self):
        duplicate = '{"block_new":false,' + json.dumps(self.default)[1:]
        for raw in (None, "{", "{}", duplicate):
            with self.subTest(raw=raw):
                if raw is not None:
                    self.path.write_text(raw, encoding="utf-8")
                run = self.run_gate("--policy", self.path)
                self.assertEqual(run.returncode, 2)
                self.assertEqual(run.stdout, "")
                error = json.loads(run.stderr)
                self.assertEqual(error["decision"], "ERROR")
                self.assertIn("policy", error["reason"].lower())

    def test_default_and_strict_policy_cli(self):
        default = self.run_gate()
        explicit = self.run_gate("--policy", DEFAULT_POLICY)
        self.assertEqual((default.returncode, explicit.returncode), (0, 0))
        self.assertEqual(default.stdout, explicit.stdout)
        self.assertEqual(set(json.loads(default.stdout)),
                         {"decision", "new", "existing", "no_longer_reported", "blockers"})

        review = self.run_gate("--details")
        self.assertEqual(review.returncode, 0)
        priority = json.loads(review.stdout)["priority"]
        self.assertEqual(priority[0]["previous_severity"], "HIGH")
        self.assertIsNone(priority[0]["block_reason"])

        strict = self.run_gate("--details", "--policy", ROOT / "config" / "strict.json")
        self.assertEqual(strict.returncode, 1)
        self.assertEqual(strict.stderr, "")
        result = json.loads(strict.stdout)
        self.assertEqual(result["decision"], "BLOCK")
        self.assertEqual([row["reason"] for row in result["blockers"]], ["increased_within_group"])
        self.assertEqual([row["advisory"] for row in result["priority"]],
                         [row["advisory"] for row in priority])
        self.assertEqual([(row["advisory"], row["change"]) for row in result["priority"]],
                         [("DEMO-002", "increased"), ("DEMO-001", "decreased")])
