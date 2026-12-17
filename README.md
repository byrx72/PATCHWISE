# PATCHWISE · 10-day DevSecOps project

A reviewer needs to know what changed between two dependency reports. PATCHWISE compares them, removes duplicate rows and reports a policy decision. The included campus event app scenario uses fictional data. The CI demo checks the supplied candidate JSON. It cannot certify the code in a repository.

## First 10 minutes

1. Extract the ZIP. In VS Code choose **File → Open Folder** and select the inner folder containing this file, AGENTS.md and gate.py. Keep the hidden .github and .vscode folders.
2. Install [Python](https://www.python.org/downloads/) 3.10+ (3.12 recommended) and [Git](https://git-scm.com/downloads). Install Microsoft's Python extension in VS Code. Use **Ctrl+Shift+P → Python: Select Interpreter** and choose the Python installation.
3. Open **Terminal → New Terminal**. Run the following commands in the project root. On Fedora use `python3` instead of `py -3`. On Windows use `python` if the launcher is unavailable and you checked its version.

```powershell
py -3 --version
git --version
py -3 -m unittest discover -s tests -v
py -3 gate.py --summary examples/main.json demo/candidate.json
py -3 dashboard.py --open
```

Expect 17 passing tests and PASS on the initial candidate. The dashboard shows your working copy plus two saved fictional examples. Open reports/index.html manually if your browser does not open. Rebuild it after changing a file. Nothing needs to be installed with pip for these steps.

**Without commands** use **Terminal → Run Task → PATCHWISE - Run all tests** or **PATCHWISE - Open dashboard**. Use F5 to debug the candidate. VS Code may ask you to trust the folder. Review the code and tasks first. The Python terminal commands above also work without any editor extensions.

## What to do next

- [Connect GitHub and run the red/green exercise](docs/GITHUB.md)
- [Daily tasks and Codex prompts](docs/PLAN.md)
- [API, Docker and troubleshooting](docs/RUN.md)
- [Evidence log to fill in](docs/EVIDENCE.md)
- [Security boundaries](SECURITY.md)

## Compare reports

```powershell
py -3 gate.py --summary examples/main.json examples/pull-request.json
py -3 gate.py --summary examples/main.json examples/after-fix.json
py -3 gate.py --trivy --summary examples/trivy-main.json examples/trivy-change.json
```

| Exit | Meaning | Action |
| --- | --- | --- |
| 0 · PASS | No new blocker under this policy | Review other findings separately |
| 1 · BLOCK | A new HIGH or CRITICAL finding, or a known finding crossing into that group | Investigate the dependency and rerun after a fix |
| 2 · ERROR | Missing, malformed or unsupported input | Check coverage and data before making a decision |

The first and third examples intentionally return 1. Omit --summary for JSON. The CLI can import the narrow Trivy format described in [the run guide](docs/RUN.md). The web dashboard uses the teaching format only.

## File map

| Files | Purpose |
| --- | --- |
| AGENTS.md and context/ | Codex instructions and all nine project context documents |
| gate.py and trivy_adapter.py | Comparison engine, validation, policy and import |
| examples/ and demo/candidate.json | Fixed examples and editable input |
| tests/ | Standard-library unit and command-line tests |
| dashboard.py and dashboard.html | SQLite history and local HTML report |
| api.py and requirements.txt | Optional FastAPI service and dependencies |
| Dockerfile, .dockerignore and compose.yaml | Optional local container |
| .vscode/ | Run tasks, test discovery, debugging and suggested extensions |
| .github/ | Actions workflow and pull request template |
| .gitignore | Keep the database, generated reports, environments and local files out of commits |

## What the prototype demonstrates

Finding identity combines target, ecosystem, package and advisory. Sets identify new, shared and absent entries. Hash indexing takes linear time on average. Sorting for stable output can take O(n log n). Missing entries alone do not prove remediation. A HIGH becoming CRITICAL is already in the blocking group and does not trigger this version's new-risk policy. Document whether you would change that.

The 10-day release uses Python, SQLite, a generated HTML page, optional FastAPI and GitHub Actions. A trusted scanner pipeline, PostgreSQL, authentication, ML, a separate React frontend and production deployment are follow-up projects.
