# Run guide

Open the project folder in VS Code. Run the core commands from README.md first. No accounts or API keys are needed for the offline examples.

## Day 3 · Trivy import

Run the --trivy example in the README. It uses fictional JSON and exercises the importer. If you have equivalent, authorized reports for the same project, keep them under reports/ and substitute the two paths. The importer currently expects exactly one npm target named package-lock.json in SchemaVersion 2, Class lang-pkgs and an explicit Vulnerabilities list. Some valid scanner outputs omit the list when clean. This importer deliberately returns ERROR for that case. Reject ambiguous input until coverage and scan success can be verified independently. Do not insert an empty list to obtain a pass. Incomplete data, unknown severity, conflicting records or files larger than 1 MB may be rejected. The importer cannot verify the scanner, repository or revision. See [Trivy reporting](https://trivy.dev/docs/latest/guide/configuration/reporting/).

## Day 4 · SQLite

Run the dashboard twice. From a Python interactive prompt in the project root, use the following steps. The first check should still return 2. The working copy is a live preview and is excluded from stored examples.

```python
import sqlite3
db = sqlite3.connect("reports/history.sqlite3")
print(db.execute("SELECT count(*) FROM runs").fetchone())
print(db.execute("SELECT id, label, created FROM runs ORDER BY id").fetchall())
db.close()
exit()
```

## Day 6 · Optional service

Choose one platform. Internet access is needed for dependency installation. These commands avoid shell activation scripts. The local server listens only on your own machine. Press Ctrl+C to stop it.

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port 8000
```

**Fedora**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Open [the dashboard](http://127.0.0.1:8000/), [health](http://127.0.0.1:8000/health), [history](http://127.0.0.1:8000/api/runs) and [API docs](http://127.0.0.1:8000/docs). Expect two stored examples. The dashboard additionally shows the current candidate. For the VS Code API task, first select the .venv interpreter.

## Day 7 · Docker

Stop the local server first. With Docker Engine and Compose available, run these lines separately. Wait for the service to become healthy before opening the links above. The container holds its own disposable copy of the examples and database. Rebuild after changing inputs.

```sh
docker compose config
docker compose up --build -d
docker compose ps
docker compose logs dashboard
docker compose down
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
