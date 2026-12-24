"""Optional local integration check. No dependency is installed or imported."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True, help="Prepared Trivy cache")
    args = parser.parse_args()
    binary = args.binary.resolve(strict=True)
    cache = args.cache.resolve(strict=True)
    metadata = cache / "db" / "metadata.json"
    profile = ["fs", "--disable-telemetry", "--skip-db-update", "--offline-scan",
               "--scanners", "vuln", "--format", "json"]
    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    folder = Path(tempfile.mkdtemp(dir=reports, prefix="pip-demo-"))
    print("Private demo directory", folder, flush=True)
    claims = dict(project="isolated-pip-demo", targets={"requirements.txt": "pip"})
    # Historical pins are plain text for the scanner. Never run pip against them.
    for side, pin in (("baseline", "2.31.0"), ("candidate", "2.28.0")):
        source = folder / side
        source.mkdir()
        data = f"requests=={pin}\n".encode()
        (source / "requirements.txt").write_bytes(data)
        output = folder / f"{side}.json"
        db = metadata.read_bytes()
        subprocess.run([binary, *profile, "--cache-dir", cache, "--output", output, side],
                       check=True, cwd=folder, timeout=120)
        if db != metadata.read_bytes():
            raise ValueError("Trivy database metadata changed during scan")
        body = output.read_bytes()
        claims[side] = dict(revision=sha256(data).hexdigest(), digest=sha256(body).hexdigest(),
                            version=json.loads(body)["Trivy"]["Version"], profile=" ".join(profile),
                            database=json.loads(db)["UpdatedAt"], complete=True)
    evidence = folder / "coverage.json"
    evidence.write_text(json.dumps(claims, indent=2), encoding="utf-8")
    return subprocess.run([sys.executable, ROOT / "gate.py", "--trivy", "--summary",
                           folder / "baseline.json", folder / "candidate.json",
                           "--coverage", evidence]).returncode


if __name__ == "__main__":
    try:
        sys.exit(run())
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        print("Demo failed. Check Trivy, database and scan output.", file=sys.stderr)
        sys.exit(2)
