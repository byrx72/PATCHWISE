"""Deliberately narrow importer for a single npm lockfile in a Trivy v2 report."""
from engine.reports import normalize, read_document


def load_trivy(path):
    doc = read_document(path)
    if not isinstance(doc, dict) or doc.get("SchemaVersion") != 2:
        raise ValueError("Expected Trivy SchemaVersion 2")
    results = doc.get("Results")
    if not isinstance(results, list) or len(results) != 1:
        raise ValueError("Expected exactly one npm target")
    target = results[0]
    if (not isinstance(target, dict) or target.get("Type") != "npm"
            or target.get("Class") != "lang-pkgs"
            or target.get("Target") != "package-lock.json"):
        raise ValueError("Only a root package-lock.json npm result is supported")
    rows = target.get("Vulnerabilities")
    if not isinstance(rows, list):
        raise ValueError("Missing explicit Vulnerabilities list. Confirm scan coverage.")
    findings = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Invalid vulnerability record")
        findings.append(dict(target=target["Target"], ecosystem="npm",
                             package=row.get("PkgName"), version=row.get("InstalledVersion"),
                             advisory=row.get("VulnerabilityID"), severity=row.get("Severity")))
    return normalize({"scope": "trivy/npm/package-lock.json", "findings": findings})
