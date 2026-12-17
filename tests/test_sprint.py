from pathlib import Path
import json
import tempfile
import subprocess
import sys
import unittest

from dashboard import sample_runs, render
from trivy_adapter import load_trivy

ROOT = Path(__file__).resolve().parents[1]


class SprintTests(unittest.TestCase):
    def run_gate(self, *args):
        return subprocess.run([sys.executable, "gate.py", *args], cwd=ROOT,
                              text=True, capture_output=True, timeout=10)

    def test_summary_one_blocker(self):
        run = self.run_gate("--summary", "examples/main.json", "examples/pull-request.json")
        self.assertEqual(run.returncode, 1)
        self.assertEqual(run.stdout.count("DEMO-002"), 1)

    def test_demo_candidate_is_valid(self):
        run = self.run_gate("--summary", "examples/main.json", "demo/candidate.json")
        self.assertIn(run.returncode, [0, 1])
        self.assertIn("blockers", run.stdout)

    def test_summary_pass(self):
        run = self.run_gate("--summary", "examples/main.json", "examples/after-fix.json")
        self.assertEqual(run.returncode, 0)
        self.assertIn("PASS", run.stdout)

    def test_summary_error(self):
        run = self.run_gate("--summary", "examples/main.json", "examples/trivy-main.json")
        self.assertEqual(run.returncode, 2)
        self.assertEqual(json.loads(run.stderr)["decision"], "ERROR")

    def test_trivy_import(self):
        run = self.run_gate("--trivy", "examples/trivy-main.json", "examples/trivy-change.json")
        self.assertEqual(run.returncode, 1)
        self.assertEqual(json.loads(run.stdout)["blockers"][0]["package"], "demo-tickets")

    def test_ambiguous_coverage(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "scan.json"
            for rows in ([], [{}], [{"Type":"npm","Class":"lang-pkgs","Target":"package-lock.json"}]):
                f.write_text(json.dumps({"SchemaVersion": 2, "Results": rows}))
                with self.assertRaises(ValueError):
                    load_trivy(f)

    def test_history_and_escaping(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "demo.sqlite3"
            sample_runs(db)
            runs = sample_runs(db)
            self.assertEqual([r["result"]["decision"] for r in runs], ["PASS", "BLOCK"])
            runs[0]["label"] = "<script>alert(1)</script>"
            self.assertIn("&lt;script&gt;", render(runs))
            self.assertNotIn("<script>", render(runs))
