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
