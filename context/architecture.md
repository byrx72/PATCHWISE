# Architecture

The CLI reads two local files. load_report validates each file and builds an index. compare calculates differences and applies the policy in memory. main prints JSON and returns the process status. The CLI runs independently of the database and web service.

## Teaching format

Both reports must carry the same scope label. Each contains an explicit findings list. Each finding has six nonempty strings. See examples/main.json.

| Field | Role |
| --- | --- |
| target | Relative dependency file or logical target |
| ecosystem | Package namespace such as npm or pip |
| package | Package name as provided |
| advisory | Stable identifier, fictional in demos |
| version | Installed version, recorded as evidence |
| severity | LOW, MEDIUM, HIGH or CRITICAL |

The first four fields form the case-sensitive key. Including severity in the key would hide escalations. Including version would count a still-affected upgrade as a new issue. The trade-off is that this simplified format cannot represent multiple versions for one key in one report. Reject ambiguity until the adapter can model dependency paths.

## Policy and output

- BLOCK (1) for a new HIGH or CRITICAL finding or a previously LOW or MEDIUM finding entering that group.
- PASS (0) otherwise, including an existing HIGH becoming CRITICAL under this initial policy. Revisit that case with the reviewer.
- ERROR (2) for an unreadable, invalid or incomparable file. Errors go to stderr. Normal results go to stdout.

The three categories new, existing and no_longer_reported partition all keys. Blockers are a subset of new and existing. Never add the blocker count to the finding total.

For a future database, store repository, commit, scan run, finding identity and observations separately. Keep severity and version on observations. That makes a timeline possible without overwriting earlier evidence.

## Sprint extensions

--summary formats the same decision. --trivy switches the input adapter. Read docs/RUN.md for restrictions. dashboard.py saves two synthetic outcomes in SQLite, keyed by a hash of label plus canonical result, and adds a current candidate preview to the page. The preview is separate from stored history. Only the HTML and API layers depend on saved state. The API uses FastAPI with three read-only routes. The optional Compose service exposes a local port. The demo-policy job reads a committed fixture and returns the CLI status directly.
