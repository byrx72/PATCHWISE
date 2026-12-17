# My PATCHWISE project log

Replace each pending entry with your own result. Keep secrets, personal details and raw private reports out of evidence.

| Day | Evidence | My result |
| --- | --- | --- |
| 1 | First commit and green Actions link | `4d97087` on `main`. Both jobs passed. [Actions run #1](https://github.com/byrx72/PATCHWISE/actions/runs/50154806592) |
| 2 | New boundary test and explanation | Pending |
| 3 | Adapter error and expected block | Pending |
| 4 | Row count before and after rerun | Pending |
| 5 | Dashboard screenshot and UX change | Pending |
| 6 | Health response and endpoint check | Pending |
| 7 | Container status or documented blocker | Pending |
| 8 | Red and green runs from one PR | Pending |
| 9 | Benchmark table, machine and limitations | Pending |
| 10 | Fresh clone result and demo link | Pending |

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

## What I built personally

Day 01 changes add a Git-root check to the setup guide and tighten the Docker context allowlist. File exceptions now name the five supplied examples and the one editable candidate. New image fixtures need an explicit entry in `.dockerignore`.

## Limitations and next steps

The CLI and hosted workflow accept fictional fixtures, and the optional Trivy importer consumes existing JSON. The input formats do not establish scanner identity, scan coverage or which commits were scanned. Trusted report generation and an independently controlled policy would be needed for production use.

GitHub reported `byrx72/PATCHWISE` as public, `main` as unprotected and no active rules for `main`. The Day 01 private visibility target is therefore open. No repository settings or remote branches were changed. Docker Engine was unavailable, so the image build and health check remain planned for Day 07. The optional API runtime and red/green PR exercise remain planned for Days 06 and 08.
