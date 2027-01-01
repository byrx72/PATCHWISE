# Architecture

`gate.py` selects a loader and policy, calls `engine.comparison.analyze` and formats stdout. The CLI needs only Python 3.10+ and the standard library. Its default policy path is relative to the project. Explicit paths resolve from the caller's working directory.

- `engine/reports.py` reads bounded UTF-8 JSON, rejects duplicate fields and normalizes native reports. `trivy_adapter.py` maps npm and pip targets into that same format. It checks coverage and associates fixes by identity before the scan-independent comparison. Only summaries and detailed JSON expose the extra information.
- Each report has a matching scope and an explicit findings list. Each row has six nonempty strings. The case-sensitive tuple of target, ecosystem, package and advisory identifies the finding. Version and severity are observations. Conflicting rows for one key are errors until dependency paths can distinguish them.
- `engine/comparison.py` looks up candidate keys in the baseline and finds missing keys by set difference. New and existing partition the candidate. Existing splits into increased, decreased and unchanged severity. Absent findings belong to the baseline only.
- `engine/policy.py` validates the full policy and produces blocking reasons. Warnings and blockers label existing or new entries. Never add them to the total. See [algorithm](../docs/ALGORITHM.md).
- `engine/prioritization.py` orders candidate findings for `--summary` and `--details`. Ranking cannot change the decision.
- `gate.compare` returns the original five fields in stable order. PASS returns 0 and BLOCK returns 1. Bad input returns ERROR on stderr and exit 2.

The dashboard stores two synthetic outcomes keyed by a hash of label and canonical result JSON in SQLite. The history queries use SQLite JSON functions across all saved bodies in the single demo scope. They group decisions and track each identity in import order without counting blocker copies. The page shows the latest 20 runs. The working copy remains a separate preview. It uses the engine's analysis, ranking, baseline versions and loaded policy. Saved results retain only the original five fields.

The optional FastAPI app builds the dashboard at startup. Its app factory accepts a database path so smoke tests can run in a temporary directory. The root route refreshes the working copy on each request. `/api/runs` shares the 20-row history query. `/health` counts the full archive without decoding result bodies. Compose binds the host port to loopback. The container runs as UID 10001 and generates its own disposable reports. The demo-policy job returns the CLI status for a committed fixture.

The optional `tools/trivy_demo.py` runs a local scanner on two isolated pip manifests and records coverage evidence in ignored storage. The gate itself stays offline. See [Trivy import](../docs/TRIVY.md).
