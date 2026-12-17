# PATCHWISE in ten days

Budget 3–4 focused hours per day. Start from the supplied reference code. Reserve the last 20 minutes each day for tests, a small commit, and an entry in docs/EVIDENCE.md and context/progress-tracker.md. The command examples in README.md use Windows. On Fedora use python3.

## 1 · Set up the repository
Read README.md and docs/GITHUB.md. Open the folder, select Python, run all 17 tests and publish privately. Check origin and both Actions jobs.
- Done when you can link the first green run and name the two jobs.
- Codex prompt — Explain the project file map and run the current tests without changing code.

## 2 · Understand the gate
Trace DEMO-002 through gate.py. Compare the blocked and corrected fixtures. Add a test for the existing HIGH to CRITICAL case. Decide whether the current policy is acceptable and document your decision.
- Done when you have at least 18 tests and can explain why a duplicate does not double the blocker count.
- Codex prompt — Help me write one boundary test for HIGH becoming CRITICAL. Preserve the current policy and explain the comparison.

## 3 · Validate scanner reports
Read trivy_adapter.py. Run the two Trivy-shaped examples together. In a temporary copy under reports/ remove the Vulnerabilities field. Compare that copy and add a test for an unsupported ecosystem.
- Done when the fictional new HIGH returns 1 and the ambiguous report returns 2.
- Codex prompt — Trace the fields through the npm adapter. Add a test proving unsupported input cannot be mistaken for a clean scan.

## 4 · Learn the database
Run dashboard.py twice. Use the SQL in docs/RUN.md. Explain the unique fingerprint. Write a query grouping saved runs by decision using SQLite JSON extraction if available or decode the JSON in Python.
- Done when both runs leave exactly two saved examples and the grouping shows one PASS and one BLOCK.
- Codex prompt — Show the insert transaction and explain why repeated imports do not create duplicates.

## 5 · Improve the dashboard
Open the generated HTML. Add a short explanation of the current policy threshold near the heading. Verify keyboard scrolling in a narrow window and capture a screenshot. Keep the working copy distinct from saved history.
- Done when a reader can tell what changed, what blocked and which item remains unresolved.
- Codex prompt — Add a visible policy explanation and test that malformed working input shows ERROR. Retain HTML escaping.

## 6 · Exercise the API
Use docs/RUN.md to launch FastAPI. Inspect /health, /api/runs and /docs. Add a small smoke test that checks the health response after startup. Avoid adding runtime dependencies to the offline CLI.
- Done when the health endpoint responds, history has two entries and the test output is saved.
- Codex prompt — Explain how the same history powers HTML and JSON. Write a local smoke test with Python urllib.

## 7 · Package with Docker
Read Dockerfile and compose.yaml. Build the image, check the health status, compare the host and container results, and shut it down. Document any unavailable tooling.
- Done when the container responds locally and you can explain why the port binds to 127.0.0.1. Mark Docker pending if unverified.
- Codex prompt — Review my Docker configuration for file selection, non-root execution and port exposure.

## 8 · Demonstrate CI
Follow the two-commit exercise in docs/GITHUB.md exactly. Keep tests green while the policy job fails, then update the same branch with the corrected example. Capture both run links.
- Done when the same PR has a failed check and a later successful check, with the triggering advisory explained.
- Codex prompt — Explain the difference between a red policy job, failed unit tests and required branch checks. Do not weaken the policy.

## 9 · Measure and review
Run benchmark.py. It measures in-memory comparison with 30 samples for each size. Record the machine, Python version, median and p95. Explain the effect of sorting and the limits of synthetic data. Review SECURITY.md and the file list from git ls-files.
- Done when you have a reproducible table and a paragraph explaining why the CI fixture cannot prove scanner authenticity.
- Codex prompt — Review my measured data, check the percentile calculation and identify an important limitation.

## 10 · Reproduce and present
Clone the repository into a fresh directory. Follow your own README, rerun all tests and regenerate the dashboard. Record a 90-second demo. Include the problem, red and green PR checks, dashboard and one limitation. Update the README with your own evidence, push it, then optionally tag the verified commit v0.1.0.
- Done when someone else can follow your setup without local files, credentials or your original development environment.
- Codex prompt — Review my README against a clean checkout. Flag unverified claims and help me explain my work in an interview.
