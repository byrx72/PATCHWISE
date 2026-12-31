# Progress

Supplied reference implementation includes gate, importer, 17 tests, example inputs, SQLite history, HTML report, FastAPI endpoints, Docker definitions and a GitHub Actions workflow.

Follow docs/PLAN.md and record portfolio results in docs/EVIDENCE.md. Keep local tests, hosted CI, real scanner runs and Docker verification separate.

After each session record the change, tests, remaining limitations and next task below.

## Day 01 · 18 December 2026

- Verified the inner `patchwise` repository on `main`. The local commit `4d97087` matches the live `refs/heads/main` on `https://github.com/byrx72/PATCHWISE.git`.
- Ran all 17 tests using Python 3.14.2. Checked the three CLI exit codes, duplicate handling, the fictional Trivy-shaped import, generated HTML and the SQLite history.
- Confirmed both hosted jobs, `tests` and `demo-policy`, succeeded for `4d97087`. [GitHub Actions run #1](https://github.com/byrx72/PATCHWISE/actions/runs/50154806592)
- Added a Git-root check to the setup guide and restricted the Docker build context to runtime files and named sample fixtures. Verified `.gitignore`, the Docker ignore matcher and the Compose configuration.
- GitHub reports the repository as public and `main` as unprotected. Remote settings were inspected only. Docker Engine was unavailable locally. The API runtime, image build, real scans and PR red/green exercise are pending.
- Day 02 traces `DEMO-002` through the gate and adds a test for an existing HIGH finding becoming CRITICAL under the current policy. [Day 01 evidence](../docs/EVIDENCE.md#day-01-verification)

## Day 02 · 25 December 2026

- Split validation, comparison, policy and ranking into `engine/`. Added validated default and strict policies, severity changes, warnings, ranked summaries and opt-in `--details` JSON. Kept the dashboard and default JSON contract intact.
- Preserved the default focus on new severe risks. HIGH → CRITICAL remains visible and passes by default. The strict policy blocks it. Ranking stays the same. [Algorithm](../docs/ALGORITHM.md)
- Verified 17 original tests before editing and 30 final tests on both Windows and Ubuntu under WSL. All 25 single-key transitions matched Day 01. Verified exits 0, 1 and 2, dashboard history, fictional npm import, benchmark and local workflow commands. [Day 02 evidence](../docs/EVIDENCE.md#day-02-verification)
- Updated the Docker file selection and checked Compose configuration. A built image, hosted Day 02 checks and real scan coverage remain unverified. The priority order uses only severity and change evidence.
- Day 03 will integrate Trivy with an owned project, compare equivalent revisions and test incomplete coverage using fictional fixtures.

## Day 03 · 25 December 2026

- Added schema 2 npm and pip import across multiple targets, digest-bound coverage checks and informational fixes in summaries and detailed JSON. Preserved the native engine and original five-field output.
- Verified the initial 30 tests on Windows and 38 final offline tests on Windows and WSL. Checked default and strict decisions, rejected incomplete evidence, rebuilt the dashboard and ran the benchmark.
- Real Windows Trivy 0.77.0 scanned isolated pip manifests twice through manual and scripted runs. Both comparisons passed with four warnings. No packages were installed. [Evidence](../docs/EVIDENCE.md#day-03-verification)
- Limits include unauthenticated claims, rejected missing vulnerability arrays, 1 MB per file and a single version per identity. Real npm scanning, hosted checks, API and Docker execution remain unverified.
- Day 04 will verify SQLite history deduplication and group runs by decision. Keep raw scans private.

## Day 04 · 31 December 2026

- Added SQLite queries for decision totals and finding history. The four identity fields stay fixed while version and severity can change. Explicitly absent findings have no candidate values. The original run fingerprints and stored JSON remain intact.
- Verified two imports produced two rows with matching IDs and timestamps, one PASS and one BLOCK. The full archive queries returned all 21 test runs while recent history returned 20. SQLite integrity check returned `ok`. All 41 local tests passed on Windows. [Day 04 evidence](../docs/EVIDENCE.md#day-04-verification)
- The database covers one fictional scope. Run IDs record import order. Missing rows do not establish a fix. Day 05 uses the history alongside a separate working-copy preview.

## Day 05 · 31 December 2026

- Added a ranked, policy-aware preview with version and severity changes, warnings, blocking reasons and separate absent findings. Saved examples expand independently. Failed previews show ERROR without counts.
- All 47 local tests passed on Python 3.14.2. Verified CLI exits 0, 1 and 2, five-field JSON for valid reports, escaping, seven Chrome widths and keyboard scrolling. [Day 05 evidence and screenshots](../docs/EVIDENCE.md#day-05-verification)
- Static HTML needs a rebuild after edits. Historical results lack policy snapshots. No hosted checks, new scanner run, API startup or Docker build was verified during Days 04–05.
- Day 06 will exercise the optional FastAPI service, add a startup smoke test and compare the API responses with dashboard history.

## Day 06 · 31 December 2026

- Added isolated FastAPI startup tests using a real Uvicorn server, temporary storage and loopback HTTP. Health counts the full archive. With 21 saved runs the history endpoint still returns the latest 20.
- All 49 tests passed in the Windows service environment. Without optional packages, 47 passed and two skipped. Verified two saved examples, matching SQLite JSON and dashboard HTML, HTTP 405 on POST and clean host shutdown. [Day 06 evidence](../docs/EVIDENCE.md#day-06-verification)
- Health does not describe release safety. The unauthenticated API is for local fictional data. Day 07 compares the container with this host baseline.

## Day 07 · 31 December 2026

- Built and ran the local Compose service. Verified health, UID 10001, loopback-only port 8000, all 20 packaged files, SQLite integrity, HTTP responses and six host versus container CLI results. Both saved runs survived a restart. Removed the service and network and verified the port closed. [Day 07 evidence](../docs/EVIDENCE.md#day-07-verification)
- Repeated discovery with 49 passing tests in the virtual environment and 47 passing plus two optional skips in the standard-library environment. No new scanner or hosted CI run was used for these checks.
- Container history is disposable. The base image and package versions remain unlocked. Day 08 is the two-commit GitHub Actions PR exercise. Ask before publishing or pushing.

## Day 08 · 31 December 2026

- [PR #1](https://github.com/byrx72/PATCHWISE/pull/1) changed only the demo candidate. The first PR run passed tests and failed demo-policy. Both jobs passed on the corrected commit. Merged as `8520d99`. [Run links and local checks](../docs/EVIDENCE.md#day-08-verification)
- The fixture now uses version 1.0. No branch protection was changed. A production check would need trusted inputs and required status checks. Day 09 measures comparison cost and reviews those trust boundaries.

## Day 09 · 31 December 2026

- Profiled before optimizing. Switched the finding record to a named tuple and reused dictionary lookups. The local 2,000-finding median went from 2.1450 to 1.5689 ms across 30 samples per version. [Full table and limitations](../docs/EVIDENCE.md#day-09-verification)
- Verified 50 transition cases and 18 CLI comparisons against the merged Day 08 code. Added regression tests for the byte limit and malformed scan metadata. All 51 tests passed with the optional dependencies.
- Reviewed tracked files, policy trust and scan coverage. The demo still relies on editable inputs. Day 10 checks a fresh clone and prepares the portfolio walkthrough.

## Day 10 · 31 December 2026

- Reproduced setup in a clean clone. The standard-library run passed 49 tests with two optional skips. A fresh service environment passed all 51 after retrying the optional installation. Verified seven CLI cases, repeatable HTML and SQLite output, all three benchmark sizes and a clean working tree. [Day 10 evidence](../docs/EVIDENCE.md#day-10-verification)
- Updated the README and prepared the [90-second demo](../docs/DEMO.md) with hosted results and CV wording. The ten-day portfolio scope is complete.
- Production use would require independent workflow and policy control, verified scanner provenance and coverage, and enforcement through required checks. No production deployment or new live scan is claimed.

## Portfolio hosting · 1 January 2027

- Enabled GitHub Pages with a dedicated Actions workflow for [the public demo](https://byrx72.github.io/PATCHWISE/). Only the generated fictional HTML is uploaded. The database, private scans and FastAPI service remain outside the site.
- Local discovery passed 49 tests with two optional API skips. Verified the candidate PASS and a fresh dashboard with two saved examples. [Deployment runs](https://github.com/byrx72/PATCHWISE/actions/workflows/pages.yml) record the separate hosted results.
