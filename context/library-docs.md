# Library notes

| Tool | Convention in this project |
| --- | --- |
| argparse | Two positional paths. Keep machine-readable JSON as the default. |
| pathlib | Read a bounded number of bytes. Use temporary paths in tests. |
| json | Reject duplicate object keys using object_pairs_hook. Serialize output with json.dumps. |
| unittest | Run discovery from the repository root with the tests directory selected. |
| subprocess | Use sys.executable and a list of arguments in CLI tests. Assert the return code and parse the correct output stream. |

## Sprint libraries

- SQLite stores two demo comparisons. Always bind SQL parameters. Keep generated data under reports/.
- dashboard.py escapes report fields before inserting them in HTML.
- FastAPI and Uvicorn are limited to an optional read-only local service. See docs/RUN.md.
- trivy_adapter.py maps a strict single-target subset. Review docs/RUN.md before modifying coverage rules.
