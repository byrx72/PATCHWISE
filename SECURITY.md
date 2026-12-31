# Security boundaries

This is a local portfolio project. Use synthetic inputs. Do not commit real security reports, access tokens, private repository metadata or credentials. For a private security report, contact the maintainer privately and use a redacted reproducer.

## What could go wrong?

| Risk | Current behavior or future control |
| --- | --- |
| A missing or malformed report looks clean | Validation errors return 2. The teaching format requires explicit findings, even for an empty list. |
| A fabricated empty list looks clean | The prototype cannot establish authenticity. A real workflow must generate both reports in trusted jobs and verify scan completion, target coverage and commit identities. |
| A change edits the policy to pass | In the future, run trusted gate code and policy independent of the proposed branch. Protect workflow changes with review. |
| A finding includes instructions or markup | Treat every field as data. Use JSON output, escape UI text and avoid interpolating fields into shell commands. |
| A result disappears when a target changes | Check scan coverage before comparing. Require human review for target changes. Never mark a missing finding as a verified fix automatically. |
| An old severe risk remains open | Track it separately with an owner and deadline. PASS only describes this change under one policy. |

The included Actions workflow runs tests with read-only repository contents access. It does not need secrets or a deployment token. Do not use privileged pull request workflows to run untrusted changes.

The optional web service exposes read-only sample data. Keep it on localhost. Both the policy code and fixture data are editable in this exercise. A real merge gate would need trusted policy execution, authenticated scanner output and matching revisions.

## Trivy inputs

Keep raw scans, coverage documents, binaries and database caches under ignored `reports/`. The optional demo scans only generated manifest directories. It checks scanner exits and uses a prepared local database. Never install the demo dependencies.

The [coverage checks](docs/TRIVY.md) compare file digests, expected targets and declared scan settings. An attacker able to replace both the evidence and reports can falsify them. Use a trusted runner for enforcement. Treat advisory links and fixed versions as untrusted suggestions. The importer never follows links or runs report content.

## Trust review for the demo workflow

The [two PR results](docs/EVIDENCE.md#day-08-verification) establish what the checked-out code decided about a fictional input. The workflow grants read-only contents access and disables checkout credential persistence. The branch can still change the workflow, gate, policy and both reports together. A successful check alone cannot establish the origin of those inputs.

For a release decision, the trusted environment would need to control these inputs independently of the proposed change.

1. Select reviewed workflow, gate and policy revisions. Restrict who can change the required check. Run untrusted code without privileged credentials.
2. Resolve the intended baseline and candidate commit IDs. Generate both reports in isolated jobs with the same scanner, database, profile, filters and ignore rules.
3. Derive expected dependency targets from an independently reviewed inventory. Require completion and verify the provenance of the reports and coverage evidence before comparison. Examine target additions or removals separately.
4. Keep report bodies and local caches out of source control. Review the staged diff in addition to ignore rules. Restrict private dashboards and the API to localhost.

The Pages workflow publishes only the static HTML generated from the fictional fixtures on `main`. All displayed fields in those fixtures are public. Never substitute private data. The build job has read-only repository access. Only the deployment job receives Pages and identity token write permissions.

The native parser and Trivy importer share the same bounded JSON reader. Duplicate fields, invalid UTF-8 and nonstandard number tokens (`NaN`, `Infinity`, `-Infinity`) return ERROR even in otherwise unused metadata. The input limit is 1,000,000 bytes per file.
