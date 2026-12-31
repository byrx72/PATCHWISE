# My PATCHWISE project log

Keep secrets, personal details and raw private reports out of the portfolio.

| Day | Evidence | My result |
| --- | --- | --- |
| 1 | First commit and green Actions link | `4d97087` on `main`. Both jobs passed. [Actions run #1](https://github.com/byrx72/PATCHWISE/actions/runs/50154806592) |
| 2 | Configurable gate and priority | [30 tests passed on Windows and Ubuntu](#day-02-verification). HIGH → CRITICAL passed by default and blocked under the strict policy. |
| 3 | Local Trivy integration and coverage checks | [Real pip demo and 38 passing tests](#day-03-verification) |
| 4 | Row count before and after rerun | [Two rows after each import, one PASS and one BLOCK](#day-04-verification) |
| 5 | Dashboard screenshot and UX change | [Ranked preview, keyboard checks and screenshots](#day-05-verification) |
| 6 | Health response and endpoint check | [49 tests passed with the optional service](#day-06-verification) |
| 7 | Container status or documented blocker | [Healthy container, host parity and shutdown verified](#day-07-verification) |
| 8 | Red and green runs from one PR | [PR #1 blocked, corrected and merged](#day-08-verification) |
| 9 | Benchmark table, machine and limitations | [Profile, 30-sample timings and input checks](#day-09-verification) |
| 10 | Fresh clone result and demo link | [Fresh checkout and 90-second demo](#day-10-verification) |

## Day 01 verification

Verified on 18 December 2026 in the inner `patchwise` directory on Windows PowerShell. `py -3` selected Python 3.14.2 with SQLite 3.50.4. Git 2.53.0 had a commit identity and both `origin` URLs pointed to `https://github.com/byrx72/PATCHWISE.git`. `git ls-remote origin refs/heads/main` returned the local HEAD, so all local commits were already on the remote.

| Check | Observed result |
| --- | --- |
| `py -3 -m unittest discover -s tests -v` | 17 passed. |
| `examples/main.json` vs. `demo/candidate.json` | PASS (0). `DEMO-001` remained an existing MEDIUM finding. |
| `examples/main.json` vs. `examples/pull-request.json` | BLOCK (1). The repeated `DEMO-002` produced one new HIGH finding and one blocker. Reversing the input row order produced the same JSON result. |
| `examples/main.json` vs. `examples/after-fix.json` | PASS (0). `DEMO-001` was still present. |
| Missing candidate, malformed JSON and scope mismatch | ERROR (2) with JSON on stderr and no stdout. Normal decisions used stdout. |
| `--trivy` with the supplied Trivy-shaped JSON | BLOCK (1), with one fictional `DEMO-002` blocker. |
| `py -3 dashboard.py` | Generated `reports/index.html`. Inspected working-copy PASS and saved PASS/BLOCK cards. A malformed candidate tested in a temporary directory rendered ERROR without counts. |
| SQLite | A fresh database held two saved runs after each of two imports, one PASS and one BLOCK. Rebuilding the existing dashboard twice preserved the history rows and timestamps. `PRAGMA integrity_check` returned `ok`. |
| `.gitignore` | `git check-ignore` verified exclusions for generated reports, the SQLite database, local environments, caches, secret files and private data. Source and supplied fixtures remained trackable. |
| `.dockerignore` | Moby `patternmatcher` v0.6.0 confirmed the original directory exceptions admitted five representative extra paths. The updated rules passed 14 inclusion and 13 exclusion cases. `docker compose config --quiet` succeeded. |
| Hosted Actions | `tests` and `demo-policy` both completed successfully for the existing push of `4d97087`. The workflow exercises committed synthetic data. [Actions run #1](https://github.com/byrx72/PATCHWISE/actions/runs/50154806592) |

## Day 02 verification

Verified locally on 25 December 2026 against the Day 01 baseline at `c791173`. All 17 original tests passed before edits. The final suite passed 30 of 30 on Windows PowerShell with Python 3.14.2 and on Ubuntu under WSL with Python 3.14.4.

| Check | Observed result |
| --- | --- |
| Default compatibility | Compared the original and current gates for all 25 pairs of absent, LOW, MEDIUM, HIGH and CRITICAL. Results matched. Seven CLI cases had byte-identical stdout, stderr and matching exits, including a Trivy fixture and invalid input. |
| `main` → `pull-request` | BLOCK (1). Two unique findings. One new HIGH blocker from two identical `DEMO-002` rows and one existing MEDIUM warning for `DEMO-001`. |
| `main` → `after-fix` | PASS (0). `DEMO-001` remains. Using `pull-request` as baseline shows `DEMO-002` as no longer reported. |
| `pull-request` → `severity-changes` | One increase and one decrease. `DEMO-002` ranked first under both policies. Default PASS (0), strict BLOCK (1) for an increase within the blocking group. |
| Bad explicit policy | ERROR (2) on stderr with empty stdout for missing, malformed, incomplete and duplicate-field policies. |
| Integration | Replayed the workflow commands locally on Ubuntu. Dashboard generation succeeded and the demo candidate passed. Two sample runs stayed stable on repeat import. The fictional Trivy pair blocked. The benchmark completed 30 rounds each at 100, 500 and 2,000 findings. |
| Packaging | Compose configuration validated. A temporary copy of the 20 named runtime files generated the dashboard and ran both policy examples. Image build and container health remain unverified. |

See the [algorithm walkthrough](ALGORITHM.md) for counting, policy decisions, ranking and the focused regression test. No hosted Day 02 run or live scanner result was collected.

## Day 03 verification

25 December 2026. The original 30 tests passed on Windows at `b35b11b`. The expanded offline suite passed 38 of 38 on both Windows and Ubuntu under WSL. Fictional tests cover mixed npm and pip, duplicate and malformed records, target loss, digest mismatch, fixed versions and policy differences. The original npm comparison returned BLOCK (1). Invalid coverage returned ERROR (2).

A checksum-verified portable Trivy 0.77.0 on Windows scanned two isolated pip manifests using the same local database updated 24 December 2026 UTC. Both scanner exits were 0. The gate reported three existing and one new MEDIUM finding, four warnings and PASS (0). All four candidate findings carried fixed-version information. The optional demo reproduced the counts. License detection was skipped because the packages were never installed. Revisions identify manifest content, not Git commits.

Dashboard generation, benchmark and Compose configuration ran locally. No hosted Day 03 run, real npm scan, API launch or Docker build was verified. See [private replay instructions](TRIVY.md).

## Day 04 verification

31 December 2026 on Windows, Python 3.14.2 and SQLite 3.50.4. All 38 baseline tests passed at `ed73e69`. All 41 tests passed after adding the [history queries](RUN.md#day-4--sqlite).

| Local check | Result |
| --- | --- |
| Import the fixtures twice in a temporary database | Two rows after each import with identical IDs, timestamps and bodies. One BLOCK and one PASS. |
| Rebuild the existing dashboard twice | Still two rows. SQLite integrity check returned `ok`. The two imports had the same timestamp, so run ID gives a stable order. |
| Trace one identity through three fictional comparisons | Version 1.0 MEDIUM, then 2.0 HIGH, then explicitly absent with no candidate version or severity. Changing any identity field excluded that row. |
| Compare full history and recent results | Both archive queries included 21 test runs. The page query returned the newest 20. |

The SQL reads the existing JSON bodies so earlier fingerprints stay valid. It scans a small, single-scope archive. Import order does not establish revision chronology. An omitted finding alone cannot verify remediation.

## Day 05 verification

31 December 2026 on Windows. All 47 tests passed with `python -m unittest discover -s tests -v`. The [desktop](dashboard.png) and [phone-width](dashboard-mobile.png) captures show the generated HTML with fictional data.

- The working copy passed with one open MEDIUM warning for `DEMO-001`. Version 1.0 changed to 0.9. The proposed change ranked the unique HIGH blocker ahead of that warning. The corrected example passed.
- Compared preview decisions with the CLI for both PASS cases (0), BLOCK (1) and invalid native input (2). Successful comparisons retained the five default JSON fields. Errors used stderr alone.
- Tested missing, malformed and mismatched candidates, invalid shared inputs, escaped markup, policy changes and absent rows. The error preview contained no PASS badge, metrics or table.
- Headless Chrome showed no page overflow at 320, 390, 640, 768, 825, 1024 and 1280 pixels. At 320 pixels, Tab reached the tables, Enter expanded the policy and saved example, and ArrowRight scrolled the focused preview by 40 pixels. The saved table scrolled too.

The static preview requires a rebuild. Saved results do not include historical policy settings or prior severity. These local checks used fictional reports. No new scanner, hosted CI, API or Docker run was performed.

## Day 06 verification

31 December 2026 on Windows, starting from `67facc5`. The optional project environment used Python 3.14.2, FastAPI 0.170.8 and Uvicorn 0.58.0. See the [service commands](RUN.md#day-6--optional-service).

| Local check | Observed result |
| --- | --- |
| Full discovery | All 49 tests passed in the virtual environment. The standard-library interpreter passed 47 and skipped the two optional HTTP tests. |
| Startup on `127.0.0.1:8000` | `GET /health` returned HTTP 200 and `{"status":"ok","runs":2}`. The docs page and OpenAPI schema returned 200. |
| History and preview | `GET /api/runs` matched SQLite exactly. After update passed and Proposed change blocked. The HTML matched the generated page, including the separate working-copy PASS. |
| Read-only behavior | `POST /api/runs` returned 405. The subsequent history response was unchanged. The host server shut down before Compose started. |
| Count boundary | With 21 stored comparisons, health counted 21 and the recent history endpoint returned the newest 20. |

The startup tests bind ephemeral loopback ports and use temporary databases. Health measures the service and archive, independent of the working-copy release decision.

## Day 07 verification

31 December 2026. Built and ran the [Compose service](RUN.md#day-7--docker) in project `patchwise-verify` with Docker Engine 29.8.2 and Compose v5.6.0. The Linux image used Python 3.12.16, SQLite 3.46.1 and the same FastAPI and Uvicorn versions as the Windows host.

| Local container check | Observed result |
| --- | --- |
| Compose and port | Configuration validated. The service became healthy. Compose and the host listener both showed only `127.0.0.1:8000`. |
| Identity and permissions | PID 1 and the verification process ran as UID 10001. The reports directory was writable and the policy file was read-only to this user. |
| Runtime files | All 20 named files matched host bytes. The only extra files under `/app` were the generated HTML and SQLite database. Integrity check returned `ok`. |
| HTTP results | Health reported two runs. Saved JSON matched the host except for creation timestamps. The page matched a host render using the container timestamps. POST returned 405 with history unchanged. |
| CLI results | Compared stdout, stderr and exit codes after newline normalization. Working copy and after-fix passed (0). Proposed change, fictional Trivy import and strict severity increase blocked (1). Trivy input used as native data returned ERROR (2). |
| Restart and cleanup | The service became healthy again with both rows and timestamps intact. Compose removed its container and network. No listener remained on port 8000. Docker Desktop was stopped again. |

The container has disposable storage and no authentication. The image tag and dependency ranges can resolve differently on a future build. No live scanner or hosted workflow ran as part of these checks.

## Day 08 verification

[Pull request #1](https://github.com/byrx72/PATCHWISE/pull/1) changed only `demo/candidate.json`. Both entries below are GitHub Actions **pull_request** runs on the same PR, separate from the push runs.

| Candidate revision | Local CLI | Hosted tests | Hosted demo-policy |
| --- | --- | --- | --- |
| [83840f4](https://github.com/byrx72/PATCHWISE/commit/83840f4133759d6941e37d2a62015b6cb9fa508f) | BLOCK (1) | Passed | [Failed at the comparison step](https://github.com/byrx72/PATCHWISE/actions/runs/52932340627) |
| [21adf34](https://github.com/byrx72/PATCHWISE/commit/21adf348f34d14639ff49aaa252fa3d8b2bda0bf) | PASS (0) | Passed | [Passed](https://github.com/byrx72/PATCHWISE/actions/runs/52932445786) |

The tests accept valid reports that block. The policy job propagates the release decision. Two repeated HIGH rows became one new blocker, `DEMO-002`. The corrected report omitted that advisory and kept the existing MEDIUM warning. The final diff updates `demo-calendar` from 0.9 to 1.0. The PR merged as [8520d99](https://github.com/byrx72/PATCHWISE/commit/8520d997c08ead9b814cc9cf4820a70b81154a8d) after both checks passed.

Locally, the first revision passed 47 tests with two optional skips. The second passed 49 with the service dependencies installed. Both generated the dashboard. The hosted exercise used editable synthetic fixtures. It demonstrates the job result without establishing scan authenticity or a required merge rule.

## Day 09 verification

Windows 11 x64, Intel Core i7-1255U (10 cores, 12 logical processors), CPython 3.14.2. Ran `python benchmark.py` before and after the [comparison change](https://github.com/byrx72/PATCHWISE/commit/56a7362) on the same computer. Each cell is in milliseconds. Each size used one correctness warm-up and 30 timed comparisons per revision. P95 is the 29th sorted sample.

| Unique candidate findings | Before median | Before p95 | After median | After p95 |
| ---: | ---: | ---: | ---: | ---: |
| 100 | 0.1009 | 0.1801 | 0.0913 | 0.1255 |
| 500 | 0.5302 | 1.0078 | 0.3743 | 0.3981 |
| 2,000 | 2.1450 | 2.9685 | 1.5689 | 2.5302 |

**What was timed.** `benchmark.py` uses ordered synthetic HIGH rows. Half the candidate identities exist in the baseline. The measurement includes classification, policy evaluation, sorting by identity and assembling the five-field result. It excludes disk access, JSON parsing, normalization, optional ranking, scanner execution and HTTP. These single-machine samples vary with load and do not predict production latency.

**Why change the record type.** A separate `python -m cProfile -o reports/day09-before.prof benchmark.py` run at `8520d99` attributed 64 ms to 80,600 finding initializations, compared with 3 ms in all calls to `sorted`. The engine now uses a named tuple for the five attributes and reuses each row lookup. The [ordering rules](ALGORITHM.md#4-rank-the-review-queue) remain unchanged. Expected dictionary work is linear in the input size. Sorting up to u unique keys can cost O(u log u) on unordered data. Optional ranking adds another sort. The ordered fixture makes sorting unusually cheap.

**Regression checks.** All 51 tests passed locally with API dependencies. Against the merged Day 08 code, all 25 single-identity transitions under each of two policies matched in JSON and summary. Six CLI cases across three output modes matched stdout, stderr and exits byte for byte. A report of exactly 1,000,000 bytes passed and one extra byte returned ERROR.

**Trust review.** Three malformed fictional scans with matching digests previously passed because the JSON reader accepted nonstandard numbers in unused metadata. All now return ERROR (2). Reviewed the [workflow and coverage assumptions](../SECURITY.md#trust-review-for-the-demo-workflow), including the separate target inventory and digest checks. At review time none of the 59 tracked paths matched Git ignore rules. Checks for private directories, databases, keys, common token patterns and embedded URL credentials found no matches. This was a limited tracked-file review, with no live scan or audit of prior Git history.

## Day 10 verification

31 December 2026 on Windows with Python 3.14.2. Cloned the committed tree at `dfdee96` into a temporary directory with `git clone --no-local`. Neither `reports/` nor `.venv/` existed at startup.

- Ran `python -m unittest discover -s tests -v`. The offline suite passed 49 tests with two optional skips. A fresh virtual environment installed the service requirements, passed `pip check` and ran all 51 tests successfully. The optional installation needed a retry in a new checkout.
- Checked the working copy, blocked and corrected examples, invalid native input, fictional Trivy import and both severity policies. Confirmed exits 0, 1 and 2, five-field JSON for valid inputs and stderr alone for invalid data.
- Regenerated the dashboard twice. The HTML and both saved SQLite rows stayed identical. SQLite integrity returned `ok`. The benchmark completed all three sizes and Git status stayed clean.

The [90-second walkthrough](DEMO.md) includes the terminal commands, the two hosted PR results, limitations and a CV description. The [README](../README.md) links the demo, captures and results. The scanner and Docker evidence belongs to Days 03 and 07 respectively.

## Implementation notes

Day 01 added a Git-root check and tightened the Docker context allowlist. Day 02 added the engine, policy files and severity-change example to the allowlist. New image fixtures need an explicit entry in `.dockerignore`.

## Limitations and next steps

The CLI and hosted workflow accept fictional fixtures, and the optional Trivy importer consumes existing JSON. The input formats do not establish scanner identity, scan coverage or which commits were scanned. Trusted report generation and an independently controlled policy would be needed for production use.

At the Day 01 review GitHub reported a public repository, an unprotected `main` and no active rules for that branch. The project exercise did not change repository settings. Keep private reports out of this repository. The portfolio demonstrates local checks and a hosted policy decision. Production deployment and automatic patching remain outside its scope.
