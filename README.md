# PATCHWISE · Dependency security release gate

PATCHWISE compares dependency reports from a baseline and a proposed release. It groups duplicate findings, highlights severity changes and returns a CI exit code. The Python CLI runs offline using the standard library.

**[Live dashboard](https://byrx72.github.io/PATCHWISE/)** · [90-second demo](docs/DEMO.md) · [Test and benchmark results](docs/EVIDENCE.md)

GitHub Pages rebuilds the static dashboard from fictional examples on pushes to `main`. The optional API and SQLite database stay local.

In [PR #1](https://github.com/byrx72/PATCHWISE/pull/1), a fictional campus ticketing update introduced a HIGH advisory twice. The gate counted it once. [Tests passed while policy blocked the change](https://github.com/byrx72/PATCHWISE/actions/runs/52932340627). After the candidate report changed, [both jobs passed](https://github.com/byrx72/PATCHWISE/actions/runs/52932445786). One MEDIUM warning remained.

## Try it locally

Use Python 3.10+ from the repository root. On Windows use `py -3` if needed. On Linux use `python3`. Run the commands separately so the intentional BLOCK does not interrupt the demonstration.

```sh
python -m unittest discover -s tests -v
python gate.py --summary examples/main.json examples/pull-request.json
python gate.py --summary examples/main.json examples/after-fix.json
python dashboard.py --open
```

The first comparison deliberately returns **BLOCK (1)**. Two identical HIGH rows for `DEMO-002` count once. The second returns **PASS (0)** with one existing MEDIUM finding, `DEMO-001`. Check coverage before treating an absent finding as fixed.

The dashboard shows the policy, ranked findings and version changes for `demo/candidate.json`. The [desktop](docs/dashboard.png) and [mobile](docs/dashboard-mobile.png) captures show the earlier 0.9 candidate. The merged example now uses 1.0. Expand the two saved examples to review past decisions. The preview stays out of [SQLite history](docs/RUN.md#day-4--sqlite). Rebuild after editing a fixture. Open `reports/index.html` manually if needed. VS Code also provides test and dashboard tasks under **Terminal → Run Task**.

## Optional local service

Follow the [FastAPI setup](docs/RUN.md#day-6--optional-service) or [Docker Compose check](docs/RUN.md#day-7--docker) to serve the demo on `127.0.0.1:8000`. The health route counts all saved comparisons. `/api/runs` returns the newest 20. Only the dashboard shows the working copy. The two HTTP smoke tests run when FastAPI and Uvicorn are installed.

## Compare policies

```sh
python gate.py examples/pull-request.json examples/severity-changes.json --summary
python gate.py examples/pull-request.json examples/severity-changes.json --summary --policy config/strict.json
```

Both show the same changes. `DEMO-002` increases from HIGH to CRITICAL and `DEMO-001` drops from MEDIUM to LOW. The [default policy](config/policy.json) passes because the HIGH finding was already in the blocking group. The [strict policy](config/strict.json) blocks increases inside that group. The CRITICAL issue ranks first either way.

| Exit | Meaning under the default policy |
| --- | --- |
| 0 · PASS | No new blocker. Review remaining issues separately. |
| 1 · BLOCK | A new HIGH or CRITICAL finding, or a known issue entering that group. |
| 2 · ERROR | Invalid policy, unreadable file, invalid data or mismatched scope. |

- Omit output flags for the original JSON. Use `--details` to add a ranked `priority` list or `--summary` for a terminal review. Input errors go to stderr.
- Use `--policy PATH` for a complete JSON policy. Invalid policies stop the comparison. See [algorithm and configuration](docs/ALGORITHM.md).
- Try `python gate.py --trivy --summary examples/trivy-main.json examples/trivy-change.json` for a fictional npm import that exits 1. The [Trivy guide](docs/TRIVY.md) explains multi-target npm and pip JSON, required external coverage evidence and an optional isolated scanner demo. The dashboard uses the native format and default policy.

## Local Trivy integration

The offline gate checks the expected dependency targets and report digests before evaluating external scans. Use `--details` to inspect evidence, fixed versions and references. Keep private inputs under `reports/`.

```sh
python gate.py --trivy --details reports/baseline.json reports/candidate.json --coverage reports/coverage.json
```

See [setup and sample coverage JSON](docs/TRIVY.md) before running this command with your own files.

## Project map

| Files | Purpose |
| --- | --- |
| `gate.py`, `engine/`, `config/` | CLI, validation, comparison, policy and priority |
| `trivy_adapter.py`, `examples/`, `demo/` | Trivy dependency adapter and fictional fixtures |
| `tests/`, `benchmark.py` | Unit and CLI tests, in-memory timing |
| `dashboard.py`, `dashboard.html`, `api.py` | SQLite history, static page and optional FastAPI service |
| `Dockerfile`, `.dockerignore`, `compose.yaml` | Local container setup |
| `.github/`, `.vscode/` | Actions workflow and editor tasks |

[Roadmap](docs/PLAN.md) · [Verified results](docs/EVIDENCE.md) · [GitHub exercise](docs/GITHUB.md) · [Run guide](docs/RUN.md) · [Security boundaries](SECURITY.md)

The CI demo evaluates an editable candidate fixture. Production enforcement would need trusted policy execution and verified scans of the intended revisions.
