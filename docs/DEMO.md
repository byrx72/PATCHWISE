# PATCHWISE in 90 seconds

Open a terminal at the repository root. Run `python dashboard.py --open` and expand **Proposed change** under **Saved examples**. Have the [blocked check](https://github.com/byrx72/PATCHWISE/actions/runs/52932340627) and [corrected check](https://github.com/byrx72/PATCHWISE/actions/runs/52932445786) ready in separate tabs. The CLI and dashboard work offline. The GitHub links need a connection.

## 0–15 seconds · The problem

Show [the fictional report](../examples/pull-request.json).

> This campus ticketing report has three rows. One issue was already in main and another appears twice. Which dependency should I review first, and should the release proceed?

## 15–35 seconds · The decision

```sh
python gate.py --summary examples/main.json examples/pull-request.json
```

> PATCHWISE matches the target, ecosystem, package and advisory. Those two identical ticket rows represent one new HIGH finding, DEMO-002. It ranks first and blocks this release. The existing MEDIUM issue is a warning. The command returns exit code one.

## 35–55 seconds · The correction

```sh
python gate.py --summary examples/main.json examples/after-fix.json
```

> The corrected report has no new blockers, so the gate returns zero. DEMO-001 still appears in the dashboard. Before closing the other issue, I’d verify the dependency change and check that both scans covered the same targets.

## 55–75 seconds · The evidence

Switch between the two GitHub Actions runs on [PR #1](https://github.com/byrx72/PATCHWISE/pull/1).

> In the first run, the tests passed while the policy job failed. I changed only the candidate report. The same tests and the same policy both passed on the next commit.

## 75–90 seconds · The boundary

Return to the dashboard and point out the synthetic data label.

> This exercise uses editable fixtures. For a real release I’d run a reviewed gate and policy, generate reports for the intended commits in trusted jobs, and verify coverage. Invalid input returns exit code two so it can’t silently pass.

## If asked for more detail

- [Algorithm](ALGORITHM.md) explains how a HIGH issue becoming CRITICAL can pass under the default policy and block under the strict one.
- [Performance measurements](EVIDENCE.md#day-09-verification) separate comparison time from scanning, parsing and ranking.
- [Local service and container evidence](EVIDENCE.md#day-06-verification) covers read-only HTTP routes, SQLite, non-root execution and shutdown.

## CV wording

Built an offline Python dependency release gate with configurable severity policies and duplicate detection. Demonstrated blocked and passing GitHub Actions runs on one pull request, and verified a read-only FastAPI dashboard locally using SQLite and Docker Compose.
