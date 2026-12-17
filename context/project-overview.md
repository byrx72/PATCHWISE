# Project overview

**User** — A reviewer maintaining a university event registration service.

**Problem** — A long dependency report hides the issue introduced by a small change. Repeated rows and old findings make code review slower.

**Goal** — Compare equivalent reports, show what changed and explain each decision. The reviewer should be able to identify the package, target and advisory without reading the full scan.

**Example** — A ticketing update adds DEMO-002 at HIGH severity. The developer sees one blocker, updates the dependency and compares again. An unrelated MEDIUM finding remains visible.

**Scope** — Local Python comparison, synthetic fixtures, tests, a narrow Trivy importer, CI exercise, history viewer and optional local API.

**Outside the starter** — Executing uploaded code, active scanning of external systems, automatic patching, production deployment and AI-generated risk scores.

**Evidence of success** — Repeated inputs give repeatable results. A broken report cannot become a PASS. The demo makes the change and the remaining risk clear.
