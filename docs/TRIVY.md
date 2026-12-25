# Trivy and PATCHWISE

Trivy performs software composition analysis (SCA) by matching dependency versions against security advisories. PATCHWISE reviews the difference between two reports. The offline gate never installs packages, launches Trivy or follows advisory links.

```text
Pinned manifests → Trivy fs → two JSON files + separate coverage evidence
                              ↓
                     validate targets and evidence
                              ↓
                    normalize → compare → policy
                                    ↓
                           rank → show fixes
```

## Run the examples

In PowerShell from the project root, the fictional npm pair should BLOCK (1).

```powershell
python gate.py --trivy --summary examples/trivy-main.json examples/trivy-change.json
python gate.py --trivy --details examples/trivy-main.json examples/trivy-change.json --policy config/strict.json
```

For a real local integration check use the optional [demo](../tools/trivy_demo.py). Download the [official release archive](https://github.com/aquasecurity/trivy/releases/tag/v0.77.0) for your architecture, verify the archive SHA-256 against the published digest and extract the binary under ignored `reports/day03-local/`. See [installation options](https://trivy.dev/docs/latest/getting-started/installation/). The Windows development copy already has this binary and cache. The database preparation command needs network access.

```powershell
$dir = "reports/day03-local"
& "$dir/trivy.exe" fs --disable-telemetry --cache-dir "$dir/cache-gh" --db-repository ghcr.io/aquasecurity/trivy-db:2 --download-db-only
python tools/trivy_demo.py --binary "$dir/trivy.exe" --cache "$dir/cache-gh"
```

The demo creates two private folders with historical text-only Python pins. Never install them. It checks both scanner exits and database metadata, records manifest digests as revision identifiers and runs the gate. Fresh database contents can change results. The initial local Day 03 comparison can also be replayed without launching the scanner.

```powershell
python gate.py --trivy --summary "$dir/baseline.json" "$dir/candidate.json" --coverage "$dir/coverage.json"
```

## Supported input

The [Trivy v0.77.0 report definition](https://github.com/aquasecurity/trivy/blob/v0.77.0/pkg/types/report.go) describes the external layout. PATCHWISE supports a subset of local filesystem schema 2. See [Python coverage](https://www.trivy.dev/docs/latest/guide/coverage/language/python/).

| External field | PATCHWISE use |
| --- | --- |
| `SchemaVersion`, `Results` | Integer 2, nonempty array of results |
| `Class`, `Type`, `Target` | `lang-pkgs`, npm with `package-lock.json` or pip with `requirements.txt`. Relative subdirectories use forward slashes. |
| `Vulnerabilities` | Explicit array on every target. An empty list is allowed. |
| `VulnerabilityID`, `PkgName` | Required advisory and package |
| `InstalledVersion`, `Severity` | Required version and LOW, MEDIUM, HIGH or CRITICAL |
| `FixedVersion`, `PrimaryURL` | Optional scanner-provided fix text and HTTPS reference |
| `Trivy.Version`, `CreatedAt`, `Metadata.Commit`, `ArtifactType` | Optional scanner observations. Missing values remain null. |
| `Title`, `Description` | Free text is ignored. It cannot instruct the gate. |

Review the vendor advisory, check compatibility, test any chosen update and scan again. An absent fix means the report supplied no version. PATCHWISE never edits the manifest.

## Coverage contract

Only the two supplied fictional report contents qualify for replay without `--coverage` (LF and CRLF accepted). For external files provide a separate JSON document under `reports/`. The following is a template. Replace both example digests and all scan claims with actual evidence.

```json
{
  "project": "demo",
  "targets": {"web/package-lock.json": "npm", "requirements.txt": "pip"},
  "baseline": {
    "revision": "demo-a", "version": "0.77.0", "profile": "fs vuln offline",
    "database": "demo-snapshot", "complete": true, "digest": "<baseline SHA-256>"
  },
  "candidate": {
    "revision": "demo-b", "version": "0.77.0", "profile": "fs vuln offline",
    "database": "demo-snapshot", "complete": true, "digest": "<candidate SHA-256>"
  }
}
```

1. Establish expected targets independently from the project. Copying the intersection of two scans could hide an omitted service. Record the actual project and revision for each checkout.
2. Use the same scanner version, database snapshot and profile (options, filters and ignore rules). Confirm scan completion, inspect warnings and record the exact lowercase SHA-256 of each report. In PowerShell use `(Get-FileHash reports/baseline.json -Algorithm SHA256).Hash.ToLowerInvariant()`.
3. Both target maps must equal the expected map, including empty targets. Both completion flags must be true. Scanner versions and revisions must agree with supplied values when reported. A hash mismatch catches accidental edits and swaps.
4. Inspect `--details` for `coverage.supplied`, `scanner_reported` and `processed`. Only a local execution can observe scanner exit status directly. Imported claims and hashes cannot authenticate the producer or establish that hidden filtering never happened.

## Read the code

| Operation in `trivy_adapter.py` | Why it matters |
| --- | --- |
| `body = read_bytes(path)` | Bound file size and use the same bytes for parsing and hashing. |
| `doc = parse_document(body)` | Reject malformed UTF-8, JSON and repeated object fields. |
| `targets[target] = kind` | Remember even a target with no findings. |
| `findings.append(...)` | Translate scanner names into six native fields. This translation is the adapter pattern. |
| `normalize(...)` | Apply the same identity, severity and duplicate checks as native reports. |
| `fixes.setdefault(key, extra)` | Keep remediation separate from identity and reject conflicting advice. |
| `load_pair(...)` | Compare targets and evidence before the engine makes any decision. |

A future scanner needs its own field mapping and evidence checks. The engine still receives the same normalized rows.

## Troubleshooting

- PASS (0) can include warnings. BLOCK (1) means at least one policy rule fired. ERROR (2) means the gate cannot issue a decision. Read stderr.
- A missing vulnerability array may be legitimate Trivy output for a clean target. This importer cannot distinguish that from incomplete data. Investigate coverage and retain the original report. Never insert an empty array to get PASS.
- Unsupported ecosystems, repeated targets, unknown severity, ambiguous versions, reported errors and modified findings stop import. Only one installed version per identity is supported. Each input file is limited to 1 MB and displayed metadata strings to 200 characters.
- A pip manifest can omit transitive packages. Verify the resolved inventory separately. A missing site-packages warning in the isolated demo concerns license detection.
- Keep real reports, cache and coverage files in ignored `reports/`. Never paste private outputs into tickets or commits.
