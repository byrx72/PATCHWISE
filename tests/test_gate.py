import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from gate import load_report, compare

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples"


class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "input.json"
        self.base = load_report(DEMO / "main.json")
        self.item = next(iter(self.base[1].values()))

    def report(self, rows, scope=None):
        self.path.write_text(json.dumps({"scope": scope or self.base[0], "findings": rows}))
        return load_report(self.path)

    def run_cli(self, candidate):
        return subprocess.run([sys.executable, str(ROOT / "gate.py"),
                               str(DEMO / "main.json"), str(candidate)],
                              capture_output=True, text=True, timeout=5)

    def test_block_once_for_two_identical_rows(self):
        proc = self.run_cli(DEMO / "pull-request.json")
        self.assertEqual(proc.returncode, 1)
        data = json.loads(proc.stdout)
        self.assertEqual(data["decision"], "BLOCK")
        self.assertEqual([f["advisory"] for f in data["blockers"]], ["DEMO-002"])
        self.assertEqual(len(data["existing"]), 1)

    def test_after_fix(self):
        proc = self.run_cli(DEMO / "after-fix.json")
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(json.loads(proc.stdout)["decision"], "PASS")

    def test_escalation(self):
        candidate = self.report([dict(self.item, severity="CRITICAL")])
        self.assertEqual(compare(self.base, candidate)["blockers"][0]["reason"], "escalated")

    def test_existing_high_to_critical_does_not_block(self):
        baseline = self.report([dict(self.item, severity="HIGH")])
        critical = dict(self.item, severity="CRITICAL")
        result = compare(baseline, self.report([critical]))

        self.assertEqual(result["decision"], "PASS")
        self.assertEqual(result["blockers"], [])
        self.assertEqual(result["new"], [])
        self.assertEqual(result["existing"], [critical])

    def test_version_change_does_not_hide_existing_risk(self):
        old = self.report([dict(self.item, severity="HIGH")])
        new = self.report([dict(self.item, severity="HIGH", version="1.1")])
        result = compare(old, new)
        self.assertEqual(len(result["existing"]), 1)
        self.assertEqual(result["decision"], "PASS")

    def test_other_target_is_new_and_low_does_not_block(self):
        new = self.report([dict(self.item, target="other", severity="LOW")])
        result = compare(self.base, new)
        self.assertEqual(len(result["new"]), 1)
        self.assertEqual(len(result["no_longer_reported"]), 1)
        self.assertEqual(result["decision"], "PASS")

    def test_missing_is_not_proof_of_a_fix(self):
        result = compare(self.base, self.report([]))
        self.assertEqual(result["no_longer_reported"], [self.item])

    def test_scope_mismatch(self):
        with self.assertRaises(ValueError):
            compare(self.base, self.report([], "unrelated"))

    def test_invalid_or_conflicting_rows(self):
        for rows in [[self.item, dict(self.item, version="2")],
                     [dict(self.item, severity="UNKNOWN")], [{}], [None]]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.report(rows)

    def test_broken_input_is_an_error(self):
        for raw in ["{", "{}", '{"scope":"a","scope":"b","findings":[]}']:
            self.path.write_text(raw)
            proc = self.run_cli(self.path)
            self.assertEqual(proc.returncode, 2)
            self.assertEqual(json.loads(proc.stderr)["decision"], "ERROR")

    def test_missing_file(self):
        self.assertEqual(self.run_cli(self.path).returncode, 2)

    def test_input_limit_is_inclusive_and_rejects_trailing_bytes(self):
        valid = (DEMO / "main.json").read_bytes().ljust(1_000_000)
        self.path.write_bytes(valid)
        self.assertEqual(self.run_cli(self.path).returncode, 0)
        self.path.write_bytes(valid + b" ")
        proc = self.run_cli(self.path)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, "")
        self.assertEqual(json.loads(proc.stderr)["decision"], "ERROR")
