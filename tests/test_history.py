from pathlib import Path
import tempfile
import unittest

from dashboard import SAMPLES, decision_counts, finding_history, history, run_count, sample_runs, save
from gate import KEY_FIELDS, compare, finding_key, load_report, normalize


class HistoryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Path(directory.name) / "history.sqlite3"

    def test_repeat_import_preserves_ids_timestamps_and_totals(self):
        first = sample_runs(self.db)
        self.assertEqual(sample_runs(self.db), first)
        self.assertEqual(decision_counts(self.db), {"BLOCK": 1, "PASS": 1})
        ticket = first[1]["result"]["blockers"][0]
        observations = finding_history(self.db, finding_key(ticket))
        self.assertEqual(len(observations), 1)
        self.assertEqual(observations[0]["status"], "new")

    def test_identity_survives_version_and_severity_changes(self):
        base = load_report(SAMPLES / "main.json")
        row = next(iter(base[1].values()))
        changed = dict(row, version="2.0", severity="HIGH")
        others = [dict(row, **{field: "other"}) for field in KEY_FIELDS]
        candidate = normalize({"scope": base[0], "findings": [changed, *others]})
        empty = (base[0], {})
        save(self.db, "First", compare(empty, base))
        save(self.db, "Second", compare(base, candidate))
        save(self.db, "Third", compare(candidate, empty))

        rows = finding_history(self.db, finding_key(row))
        self.assertEqual([(r["label"], r["status"], r["version"], r["severity"]) for r in rows],
                         [("First", "new", "1.0", "MEDIUM"),
                          ("Second", "existing", "2.0", "HIGH"),
                          ("Third", "no_longer_reported", None, None)])

    def test_archive_queries_include_older_runs(self):
        base = load_report(SAMPLES / "main.json")
        for number in range(21):
            save(self.db, str(number), compare(base, base))
        self.assertEqual(len(history(self.db)), 20)
        self.assertEqual(run_count(self.db), 21)
        self.assertEqual(decision_counts(self.db), {"PASS": 21})
        self.assertEqual(len(finding_history(self.db, next(iter(base[1])))), 21)
