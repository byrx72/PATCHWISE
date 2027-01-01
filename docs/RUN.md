# Run guide

Open the project folder in VS Code. Run the core commands from README.md first. No accounts or API keys are needed for the offline examples.

## Day 3 · Trivy import

Start with [the Trivy guide](TRIVY.md) for the offline npm example, optional real pip demo and coverage template. External files require `--trivy --coverage PATH`. Missing vulnerability arrays, mismatched targets and incompatible evidence return ERROR. Keep private inputs under `reports/`.

## Day 4 · SQLite

Run `python dashboard.py` twice. With the bundled fixtures, the first import into an empty database creates two rows. The second keeps their IDs and timestamps. The working copy stays out of the database.

Try these queries at a Python prompt in the repository root. They use SQLite's JSON functions to read the existing results.

```python
from dashboard import DB, decision_counts, finding_history, history

print(decision_counts(DB))  # {'BLOCK': 1, 'PASS': 1}
print([(run["id"], run["label"], run["created"]) for run in history(DB)])
key = ("api/requirements.txt", "pip", "demo-calendar", "DEMO-001")
for row in finding_history(DB, key):
    print(row["id"], row["label"], row["status"], row["version"], row["severity"])
```

Both examples report `DEMO-001` at version 1.0 and MEDIUM severity. A lookup for `("web/package-lock.json", "npm", "demo-tickets", "DEMO-002")` returns one HIGH observation. Each example compares against main, which never contained that advisory. Its omission from the updated example supplies no evidence of a fix.

The key uses target, ecosystem, package and advisory in that order. An explicit `no_longer_reported` row has no candidate version or severity. An identity missing on both sides contributes no row. The two queries cover the entire archive in this single demo scope. The dashboard shows the 20 most recent saved comparisons. New labels or changed results can add rows.

## Day 5 · Dashboard

Run `python dashboard.py --open` after editing the fictional candidate. The [desktop screenshot](dashboard.png) shows the remaining MEDIUM warning on PASS. The working copy is a snapshot from the last build.

1. Expand **Release policy** to see which changes block. New plus existing gives the open count. Blockers and warnings label those same findings. Absent findings appear separately.
2. Follow **Review queue** in the same order as the CLI's `--details`. Version changes read from baseline to candidate. Expand **Proposed change** under **Saved examples** to see the duplicate HIGH rows counted once.
3. At a [narrow width](dashboard-mobile.png), tab to a table and use the left and right arrow keys. Enter toggles the policy and saved examples. Invalid candidate input shows ERROR without preview metrics. Saved decisions remain separate.

## Day 6 · Optional service

Choose one platform. Internet access is needed for dependency installation. These commands avoid shell activation scripts. The local server listens only on your own machine. Press Ctrl+C to stop it.

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_api.py" -v
.\.venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port 8000
```

**Fedora**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -p "test_api.py" -v
.venv/bin/python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Open [the dashboard](http://127.0.0.1:8000/), [health](http://127.0.0.1:8000/health), [history](http://127.0.0.1:8000/api/runs) and [API docs](http://127.0.0.1:8000/docs). For the VS Code API task, first select the .venv interpreter.

| Request | Expected result with the bundled data |
| --- | --- |
| `GET /health` | `{"status":"ok","runs":2}` on a fresh database. The count covers all saved runs. |
| `GET /api/runs` | Up to 20 saved runs, newest first. After update passes and Proposed change blocks. |
| `GET /` | The same saved examples and a fresh preview of the working copy. A preview error does not change history. |
| `POST /api/runs` | HTTP 405. The service offers no write route. |

The smoke tests start Uvicorn on an available loopback port with temporary SQLite and HTML files. They compare the JSON to SQLite and the served page to the generated file, then stop the server. With only the standard library, test discovery skips these two tests. No extra HTTP test client is required.

## Day 7 · Docker

Stop the host server first. Start Docker Engine and use Compose with a separate project name for this check. The build needs access to the base image and Python packages unless already cached. Rebuild after changing inputs.

```sh
docker compose -p patchwise-verify config --quiet
docker compose -p patchwise-verify up --build -d --wait --wait-timeout 100 dashboard
docker compose -p patchwise-verify ps
docker compose -p patchwise-verify port dashboard 8000
docker compose -p patchwise-verify exec -T dashboard id -u
docker compose -p patchwise-verify exec -T dashboard find /app -type f
docker compose -p patchwise-verify exec -T dashboard python gate.py examples/main.json demo/candidate.json
```

Expect a healthy service, `127.0.0.1:8000`, UID `10001` and PASS for the bundled candidate. Compare the file list to the 20 named inputs in `.dockerignore` plus the generated `reports/index.html` and `reports/history.sqlite3`. Check the same HTTP routes as Day 6. The container creates its own database, so creation timestamps can differ from the host.

Shut down this project after the checks, including after a failed start. Removing the container discards its database. The final command should list no containers.

```sh
docker compose -p patchwise-verify down
docker compose -p patchwise-verify ps -a
```

If Docker is unavailable, use the local service and document the missing container verification. Do not claim a deployment. This is a local demo without authentication. Keep it off the public internet. Dependency ranges and the base image are not locked for a reproducible production release.

## Common issues

| Symptom | Fix |
| --- | --- |
| Cannot find gate.py | Open the inner patchwise directory, then create a new terminal. |
| Missing Python interpreter | Choose Python 3.10+ in VS Code and reopen the terminal. Check py -3 --version or python3 --version. |
| ModuleNotFoundError for fastapi | Install requirements in the same environment used to start the server. |
| Port 8000 busy | Stop the other server. For local Uvicorn change --port to 8001 and adjust the browser URL. |
| Demo-policy red | Read the output. BLOCK is expected in the first half of the PR exercise. ERROR indicates invalid input. |
| No dashboard update | Run dashboard.py again for the static file, refresh for the API, or rebuild the container. |
