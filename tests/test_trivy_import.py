"""Synthetic Trivy JSON. No scanner, installed packages or network required."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from trivy_adapter import load_pair, load_trivy

ROOT = Path(__file__).resolve().parents[1]


def row(severity="HIGH", **extra):
    return dict(VulnerabilityID="DEMO-003", PkgName="demo-venue", InstalledVersion="1.0",
                Severity=severity, **extra)


def document(*rows):
    return {"SchemaVersion": 2, "Trivy": {"Version": "1.0.0"},
            "CreatedAt": "2026-12-25T04:00:00.1234567Z", "ArtifactType": "filesystem",
            "Results": [
                {"Class": "lang-pkgs", "Target": "web/package-lock.json",
                 "Type": "npm", "Vulnerabilities": []},
                {"Class": "lang-pkgs", "Target": "requirements.txt",
                 "Type": "pip", "Vulnerabilities": list(rows)},
            ]}


class TrivyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        self.base, self.candidate, self.coverage = [folder / f"{i}.json" for i in range(3)]
        self.prepare(document(), document(row()))

    def prepare(self, old, new):
        self.claims = dict(project="demo", targets={"web/package-lock.json": "npm",
                                                    "requirements.txt": "pip"})
        for name, path, data in (("baseline", self.base, old), ("candidate", self.candidate, new)):
            path.write_bytes(json.dumps(data).encode())
            self.claims[name] = dict(revision=name, version="1.0.0", database="demo-db",
                                     profile="demo-vuln", complete=True,
                                     digest=hashlib.sha256(path.read_bytes()).hexdigest())
        self.save_claims()

    def save_claims(self):
        self.coverage.write_text(json.dumps(self.claims), encoding="utf-8")

    def cli(self, status, *flags):
        proc = subprocess.run([sys.executable, str(ROOT / "gate.py"), "--trivy",
                               self.base, self.candidate, "--coverage", self.coverage, *flags],
                              text=True, capture_output=True, timeout=10)
        self.assertEqual(proc.returncode, status, proc.stderr)
        if status == 2:
            self.assertEqual(proc.stdout, "")
            self.assertEqual(json.loads(proc.stderr)["decision"], "ERROR")
        else:
            self.assertEqual(proc.stderr, "")
        return proc.stdout

    def test_mixed_targets_and_remediation(self):
        fixed = row(FixedVersion="1.2", PrimaryURL="https://example.invalid/demo",
                    Description="Ignored free text")
        other = dict(row("LOW"), VulnerabilityID="DEMO-004")
        self.prepare(document(), document(fixed, other, fixed))
        result = json.loads(self.cli(1, "--details"))
        self.assertEqual(len(result["new"]), 2)
        self.assertEqual(len(result["coverage"]["processed"]), 2)
        first, second = result["priority"]
        self.assertEqual(first["ecosystem"], "pip")
        self.assertEqual(first["fixed_version"], "1.2")
        self.assertEqual(first["reference"], fixed["PrimaryURL"])
        self.assertIsNone(second["fixed_version"])
        text = self.cli(1, "--summary")
        self.assertIn("Fixed version: 1.2", text)
        self.assertIn("No fixed version reported", text)
        self.assertNotIn("Ignored free text", text)

    def test_target_order_and_policy(self):
        old = document(row())
        old["Results"].reverse()
        self.prepare(old, document(row("CRITICAL")))
        result = json.loads(self.cli(0))
        self.assertEqual(set(result), {"decision", "new", "existing", "no_longer_reported", "blockers"})
        strict = json.loads(self.cli(1, "--policy", ROOT / "config/strict.json"))
        self.assertEqual(strict["blockers"][0]["reason"], "increased_within_group")
        self.prepare(document(row()), document(row("CRITICAL")))
        self.assertEqual(json.loads(self.cli(0)), result)

    def test_target_missing_on_either_or_both_sides(self):
        reduced = document()
        reduced["Results"].pop(0)
        for base, candidate in ((reduced, document()), (document(), reduced), (reduced, reduced)):
            self.prepare(base, candidate)
            with self.assertRaisesRegex(ValueError, "targets"):
                load_pair(self.base, self.candidate, self.coverage)

    def test_incomplete_or_incompatible_claims(self):
        for field, value in (("complete", False), ("complete", 1), ("profile", "different"),
                             ("database", "older"), ("version", "2.0"), ("revision", "")):
            with self.subTest(field=field):
                self.prepare(document(), document())
                self.claims["candidate"][field] = value
                self.save_claims()
                with self.assertRaises(ValueError):
                    load_pair(self.base, self.candidate, self.coverage)

    def test_external_evidence_and_digest_required(self):
        with self.assertRaisesRegex(ValueError, "coverage"):
            load_pair(self.base, self.candidate, None)
        self.candidate.write_bytes(self.candidate.read_bytes() + b" ")
        self.cli(2)

    def test_non_json_numbers_in_unused_metadata_cannot_pass(self):
        for number in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(number=number):
                # Even matching digests cannot make a malformed scan valid.
                self.prepare(document(), dict(document(), Extra=number))
                self.cli(2)

    def test_invalid_document_or_metadata(self):
        for patch in ({"SchemaVersion": 1}, {"SchemaVersion": 2.0}, {"Trivy": {"Version": 4}},
                      {"CreatedAt": "bad"}, {"Metadata": []}, {"ArtifactType": "container_image"},
                      {"Errors": ["partial"]}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                self.base.write_text(json.dumps(dict(document(), **patch)))
                load_trivy(self.base)
        self.base.write_text("{")
        self.cli(2)

    def test_unsupported_or_partial_target(self):
        for patch in ({"Type": "cargo"}, {"Class": "os-pkgs"}, {"Target": None},
                      {"Target": "../requirements.txt"}, {"ModifiedFindings": [{}]},
                      {"Vulnerabilities": None}, {"Vulnerabilities": [{}]}):
            doc = document()
            doc["Results"][1].update(patch)
            self.base.write_text(json.dumps(doc))
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                load_trivy(self.base)

    def test_invalid_or_conflicting_records(self):
        for rows in ([row("UNKNOWN")], [row(), row("LOW")], [row(), row(FixedVersion="2")],
                     [row(PrimaryURL="file:///demo")], [row(FixedVersion="bad\ntext")]):
            self.base.write_text(json.dumps(document(*rows)))
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                load_trivy(self.base)
