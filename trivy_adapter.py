"""Translate Trivy dependency reports without changing the native finding schema."""

from dataclasses import dataclass
from datetime import datetime
import hashlib
import re
from urllib.parse import urlsplit

from engine.reports import finding_key, normalize, parse_document, read_bytes, read_document, valid_text

FILES = {"npm": "package-lock.json", "pip": "requirements.txt"}
# Only the two shipped fictional documents qualify for evidence-free replay.
DEMO_DIGESTS = {
    "6e6154e31e0a970b3cf3f725415e764c221b5009db2ec91a58366e6406cd3aa1",
    "fe5739be37ec68578fbbe91df39a436f5789ff7cf9d140aade961fae8c7f3b78",
}


@dataclass
class Scan:
    report: tuple
    targets: dict
    fixes: dict
    metadata: dict
    digest: str
    demo: bool


def scanner_metadata(doc):
    info = doc.get("Trivy", {})
    meta = doc.get("Metadata", {})
    if not isinstance(info, dict) or not isinstance(meta, dict) or "Server" in info:
        raise ValueError("Expected local Trivy metadata")
    if "Trivy" in doc and not valid_text(info.get("Version")):
        raise ValueError("Invalid Trivy version")
    if "ArtifactType" in doc and doc["ArtifactType"] != "filesystem":
        raise ValueError("Only local filesystem scans are supported")
    if "Commit" in meta and not valid_text(meta["Commit"]):
        raise ValueError("Invalid scanner commit")
    if "CreatedAt" in doc:
        stamp = doc["CreatedAt"]
        try:
            if not valid_text(stamp) or not re.fullmatch(
                    r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,9})?(?:Z|[+-]\d\d:\d\d)", stamp):
                raise ValueError
            # Python 3.10 accepts only certain fractional second lengths.
            datetime.fromisoformat(re.sub(r"\.\d+", "", stamp).replace("Z", "+00:00"))
        except ValueError:
            raise ValueError("Invalid Trivy scan timestamp") from None
    return dict(version=info.get("Version"), created_at=doc.get("CreatedAt"),
                revision=meta.get("Commit"), artifact_type=doc.get("ArtifactType"))


def remediation(row):
    fixed = row.get("FixedVersion") or None
    url = row.get("PrimaryURL") or None
    for field in ("FixedVersion", "PrimaryURL"):
        if field in row and row[field] != "" and not valid_text(row[field]):
            raise ValueError("Invalid remediation metadata")
    if url:
        parts = urlsplit(url)
        if parts.scheme != "https" or not parts.hostname or parts.username is not None:
            raise ValueError("Expected HTTPS advisory URL without credentials")
    return dict(fixed_version=fixed, reference=url)


def parse_scan(path):
    body = read_bytes(path)
    doc = parse_document(body)
    if (not isinstance(doc, dict) or type(doc.get("SchemaVersion")) is not int
            or doc["SchemaVersion"] != 2):
        raise ValueError("Expected Trivy SchemaVersion 2")
    metadata = scanner_metadata(doc)
    results = doc.get("Results")
    if not isinstance(results, list) or not results or doc.get("Errors"):
        raise ValueError("Missing or incomplete Trivy results")
    targets, findings, extras = {}, [], []
    for result in results:
        if not isinstance(result, dict) or result.get("Class") != "lang-pkgs":
            raise ValueError("Expected dependency targets only")
        target, kind = result.get("Target"), result.get("Type")
        if not valid_text(target) or not valid_text(kind) or kind not in FILES:
            raise ValueError("Missing target or unsupported ecosystem")
        parts = target.split("/")
        if (parts[-1] != FILES[kind] or any(p in ("", ".", "..") for p in parts)
                or "\\" in target or ":" in target or target in targets):
            raise ValueError("Invalid or repeated dependency target")
        targets[target] = kind
        rows = result.get("Vulnerabilities")
        if not isinstance(rows, list) or result.get("Errors") or result.get("ModifiedFindings"):
            raise ValueError("Require explicit Vulnerabilities list and complete unfiltered results")
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("Invalid vulnerability record")
            findings.append(dict(target=target, ecosystem=kind, package=row.get("PkgName"),
                                 version=row.get("InstalledVersion"), advisory=row.get("VulnerabilityID"),
                                 severity=row.get("Severity")))
            extras.append(remediation(row))

    report = normalize({"scope": "trivy", "findings": findings})
    fixes = {}
    for finding, extra in zip(findings, extras):
        key = finding_key(finding)
        if fixes.setdefault(key, extra) != extra:
            raise ValueError("Conflicting remediation information")
    demo = hashlib.sha256(body.replace(b"\r\n", b"\n")).hexdigest() in DEMO_DIGESTS
    return Scan(report, dict(sorted(targets.items())), fixes, metadata, hashlib.sha256(body).hexdigest(), demo)


def load_trivy(path):
    """Compatibility loader. Include empty targets in the comparison scope."""
    scan = parse_scan(path)
    return ("trivy", tuple(scan.targets.items())), scan.report[1]


def load_pair(baseline, candidate, coverage):
    old, new = parse_scan(baseline), parse_scan(candidate)
    if old.targets != new.targets:
        raise ValueError("Trivy targets changed. Check missing or unexpected targets.")
    if any(old.metadata[k] != new.metadata[k] for k in ("version", "artifact_type")):
        raise ValueError("Incompatible scanner metadata")
    if coverage is None:
        if not (old.demo and new.demo):
            raise ValueError("Supply --coverage for external Trivy reports")
        claims = None
    else:
        claims = read_document(coverage)
        required = {"project", "targets", "baseline", "candidate"}
        if not isinstance(claims, dict) or set(claims) != required or not valid_text(claims["project"]):
            raise ValueError("Expected coverage project, targets, baseline and candidate")
        if claims["targets"] != old.targets:
            raise ValueError("Expected targets differ from processed targets")
        fields = {"revision", "version", "profile", "database", "complete", "digest"}
        for label, scan in (("baseline", old), ("candidate", new)):
            side = claims[label]
            if (not isinstance(side, dict) or set(side) != fields or side["complete"] is not True
                    or not all(valid_text(side[k]) for k in fields - {"complete"})):
                raise ValueError(f"Incomplete {label} scan evidence")
            if side["digest"] != scan.digest:
                raise ValueError(f"Wrong {label} report digest")
            for key in ("revision", "version"):
                if scan.metadata[key] is not None and scan.metadata[key] != side[key]:
                    raise ValueError(f"Scanner {key} disagrees with coverage")
        for field in ("version", "profile", "database"):
            if claims["baseline"][field] != claims["candidate"][field]:
                raise ValueError(f"Incompatible scanner {field}")
    evidence = dict(supplied=claims, processed=old.targets,
                    scanner_reported=dict(baseline=old.metadata, candidate=new.metadata))
    return old.report, new.report, evidence, new.fixes
