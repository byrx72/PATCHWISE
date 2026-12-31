from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import dashboard
from dashboard import SAMPLES, current_runs, history, render, sample_runs
from engine.policy import load_policy


class DashboardTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.db = self.root / "history.sqlite3"
        self.candidate = self.root / "candidate.json"
        self.saved = sample_runs(self.db)
        self.main = json.loads((SAMPLES / "main.json").read_text(encoding="utf-8"))

    def preview(self, path):
        page = render(current_runs(self.db, path))
        article, saved = page.split('<section id="history">')
        self.assertIn("After update", saved)
        self.assertIn("Proposed change", saved)
        self.assertEqual(history(self.db), self.saved)
        return article.split("<article>")[1]

    def test_preview_prioritizes_unique_blocker_and_preserves_warning(self):
        article = self.preview(SAMPLES / "pull-request.json")
        self.assertIn(">BLOCK<", article)
        self.assertIn("HIGH / CRITICAL", article)
        self.assertLess(article.index("DEMO-002"), article.index("DEMO-001"))
        self.assertEqual(article.count("DEMO-002"), 1)
        self.assertIn("new finding in blocking group", article)
        self.assertIn(">Warning<", article)
        self.assertIn("<dt>Open findings</dt><dd>2</dd>", article)
        self.assertIn("<dt>Blockers</dt><dd>1</dd>", article)

    def test_severity_and_version_changes_follow_loaded_policy(self):
        self.main["findings"][0].update(version="2.0", severity="HIGH")
        self.candidate.write_text(json.dumps(self.main), encoding="utf-8")
        article = self.preview(self.candidate)
        self.assertIn("1.0 → 2.0", article)
        self.assertIn("Increased from MEDIUM", article)
        self.assertIn("crossed blocking threshold", article)

        policy = load_policy()
        custom = replace(policy, blocking_severities=frozenset({"CRITICAL"}),
                         warning_severities=frozenset({"HIGH"}), block_threshold_crossings=False)
        with patch("dashboard.load_policy", return_value=custom):
            article = self.preview(self.candidate)
        self.assertIn(">PASS<", article)
        self.assertIn("Blocking group <b>CRITICAL</b>", article)
        self.assertIn("Warnings <b>HIGH</b>", article)
        self.assertIn("Severity rises into the group <strong>Allow", article)
        self.assertIn(">Warning<", article)

    def test_absent_is_outside_queue(self):
        self.main["findings"] = []
        self.candidate.write_text(json.dumps(self.main), encoding="utf-8")
        queue, absent = self.preview(self.candidate).split("Absent from candidate")
        self.assertIn("<dt>Open findings</dt><dd>0</dd>", queue)
        self.assertNotIn("DEMO-001", queue)
        self.assertIn("DEMO-001", absent)
        self.assertIn("Verify coverage", absent)

    def test_missing_malformed_or_mismatched_preview_never_shows_old_pass(self):
        self.assertIn(">PASS<", self.preview(SAMPLES / "after-fix.json"))
        for raw in (None, "{", '{"scope":"other","findings":[]}'):
            with self.subTest(raw=raw):
                if raw is not None:
                    self.candidate.write_text(raw, encoding="utf-8")
                article = self.preview(self.candidate)
                self.assertIn(">ERROR<", article)
                for stale in ("PASS", "<dl>", "<table>", "Review queue"):
                    self.assertNotIn(stale, article)

    def test_invalid_shared_input_replaces_previous_static_page(self):
        with patch.multiple(dashboard, DB=self.db, OUT=self.root):
            page = dashboard.build()
            with patch.object(dashboard, "SAMPLES", self.root), self.assertRaises(OSError):
                dashboard.build()
        html = page.read_text(encoding="utf-8")
        self.assertIn(">ERROR<", html)
        self.assertNotIn(">PASS<", html)

    def test_report_markup_is_text_and_tables_have_keyboard_focus(self):
        self.main["findings"][0].update(package='<script>"&</script>', target="<demo>")
        self.candidate.write_text(json.dumps(self.main), encoding="utf-8")
        page = render(current_runs(self.db, self.candidate))
        self.assertNotIn("<script>", page)
        self.assertIn("&lt;script&gt;&quot;&amp;&lt;/script&gt;", page)
        self.assertIn("&lt;demo&gt;", page)
        self.assertEqual(page.count('<table>'), 4)
        self.assertEqual(page.count('tabindex="0" role="region" aria-label='), 4)
        self.assertIn(":focus-visible", page)
