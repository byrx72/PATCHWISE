# PATCHWISE in ten days

Build a personal DevSecOps portfolio project through small features you can demonstrate and explain. Each day, run the tests, review the diff and record what worked and what is still pending in [evidence](EVIDENCE.md) and the [tracker](../context/progress-tracker.md).

## 1 · Establish the baseline
Check the repository root and interpreter, run the original tests, inspect the example decisions and verify the hosted jobs. Record the commit and run link.

## 2 · Build the comparison and policy engine
Trace duplicate `DEMO-002` rows, distinguish severity changes from blockers and compare default and strict policies. Explain priority ordering, confirm the original JSON and test PASS, BLOCK and ERROR. See [algorithm](ALGORITHM.md).

## 3 · Integrate Trivy on an owned project
Choose a project and two known revisions with comparable targets. Record the scanner version, successful completion and coverage. Compare real output with the [current importer](RUN.md), keep reports private and add fictional tests for missing coverage and unsupported ecosystems. Treat ambiguous scans as ERROR.

## 4 · Develop the database and vulnerability history
Verify two imports leave two example runs. Use SQLite to group decisions and design a history query that distinguishes finding identity from version and severity over time.

## 5 · Improve the security dashboard
Show the policy, changes, priorities and unresolved items clearly. Separate the preview from history. Test malformed input, escaping, narrow layouts and keyboard scrolling. Capture a fictional demo screenshot.

## 6 · Develop the backend API
Exercise the local FastAPI health and history routes. Add a startup smoke test, compare JSON with the dashboard and keep dependencies optional for CLI users.

## 7 · Verify Docker packaging
Build and run the Compose service. Check runtime files, non-root execution, local port binding, health and consistency with host results. Shut it down and document any unavailable tooling.

## 8 · Automate security checks with GitHub Actions
Follow the [two-commit PR exercise](GITHUB.md). Show tests passing while policy blocks the first change, then a green check on the corrected commit. Link both runs and explain which inputs a trusted workflow must control.

## 9 · Improve performance and security
Use `benchmark.py` to measure median and p95 over 30 samples per size. Record machine and Python version. Explain sorting costs, profile before optimizing and review policy trust, coverage and tracked files.

## 10 · Test and prepare the portfolio
Reproduce setup from a fresh checkout, run the suite, regenerate the dashboard and review the README. Prepare a 90-second demo covering the problem, decision, fix, CI evidence and one limitation. Keep CV claims tied to verified outcomes.
