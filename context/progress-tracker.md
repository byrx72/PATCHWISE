# Progress

Supplied reference implementation includes gate, importer, 17 tests, example inputs, SQLite history, HTML report, FastAPI endpoints, Docker definitions and a GitHub Actions workflow.

Start on Day 1 of docs/PLAN.md. Use docs/EVIDENCE.md for your own results. Do not mark hosted CI, real scanner use or Docker verification complete without evidence.

After each session record the change, tests, remaining limitations and next task below.

## Day 01 · 18 December 2026

- Verified the inner `patchwise` repository on `main`. The local commit `4d97087` matches the live `refs/heads/main` on `https://github.com/byrx72/PATCHWISE.git`.
- Ran all 17 tests using Python 3.14.2. Checked the three CLI exit codes, duplicate handling, the fictional Trivy-shaped import, generated HTML and the SQLite history.
- Confirmed both hosted jobs, `tests` and `demo-policy`, succeeded for `4d97087`. [GitHub Actions run #1](https://github.com/byrx72/PATCHWISE/actions/runs/50154806592)
- Added a Git-root check to the setup guide and restricted the Docker build context to runtime files and named sample fixtures. Verified `.gitignore`, the Docker ignore matcher and the Compose configuration.
- GitHub reports the repository as public and `main` as unprotected. Remote settings were inspected only. Docker Engine was unavailable locally. The API runtime, image build, real scans and PR red/green exercise are pending.
- Day 02 traces `DEMO-002` through the gate and adds a test for an existing HIGH finding becoming CRITICAL under the current policy. [Day 01 evidence](../docs/EVIDENCE.md#day-01-verification)
