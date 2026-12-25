# How PATCHWISE compares two reports

## 1. Build an index

`engine/reports.py` reads at most 1 MB of UTF-8 JSON per file. It rejects repeated JSON object fields before a parser can overwrite them. Native reports require a scope and explicit findings list. Each row must contain exactly six printable, trimmed strings of 1–200 characters with a supported severity. The Trivy adapter translates its supported fields into the same shape. This is **normalization**.

A Python dictionary is a hash table. Its keys must be hashable, so `finding_key` uses an immutable tuple of strings. Here is the index for `examples/pull-request.json`, with only the severity shown from each stored row.

```python
{
    ("api/requirements.txt", "pip", "demo-calendar", "DEMO-001"): "MEDIUM",
    ("web/package-lock.json", "npm", "demo-tickets", "DEMO-002"): "HIGH",
}
```

Both ticket rows use the same key and have the same six values. Assigning that row twice leaves one entry. Conflicting versions or severities for one key in the same report produce ERROR. Across reports, keeping version and severity outside the key lets an update remain visible as the same issue.

## 2. Classify each unique candidate

For baseline keys B and candidate keys C, `engine/comparison.py` uses a dictionary membership check per candidate to distinguish **new** (C − B) from **existing** (C ∩ B). It computes **no longer reported** with `old.keys() - new.keys()`. Scopes must match.

| Comparison | New | Existing | No longer reported | Default blockers |
| --- | --- | --- | --- | --- |
| main → pull-request | DEMO-002 | DEMO-001 | — | DEMO-002 |
| main → after-fix | — | DEMO-001 | — | — |
| pull-request → after-fix | — | DEMO-001 | DEMO-002 | — |

The baseline matters. Only the last comparison shows the disappearance. Check scan coverage and the actual dependency before claiming a fix.

**Candidate total = new + existing.** Existing = increased + decreased + unchanged severity. A version change alone leaves severity unchanged. Blockers and warnings label candidate findings already counted. For example, the first comparison has two unique findings, one blocker and one warning.

## 3. Apply the policy

`severity_change` compares positions in `LOW < MEDIUM < HIGH < CRITICAL`. `Policy.block_reason` then decides whether a finding blocks. The [default configuration](../config/policy.json) preserves the original focus on newly introduced severe risk.

| Required JSON field | Default | Effect |
| --- | --- | --- |
| `blocking_severities` | HIGH, CRITICAL | Defines a threshold. Include every level at or above it. |
| `block_new` | true | Block new findings in that group with reason `new`. |
| `block_threshold_crossings` | true | Block an increase into the group with reason `escalated`. |
| `block_increases_within_group` | false | When enabled, block a further rise with reason `increased_within_group`. |
| `warning_severities` | MEDIUM | Label these candidate levels for review. Warnings alone never block. |

Use JSON arrays of distinct uppercase levels and literal booleans. The blocking group must be nonempty and include all higher severities so a worse finding cannot escape the threshold. Warning levels must be separate and can be empty. Missing, extra, repeated, mistyped or unreadable settings give ERROR. An explicit policy replaces the entire default.

| Change | Classification | Default | [Strict](../config/strict.json) |
| --- | --- | --- | --- |
| LOW → MEDIUM | Increased, warning | PASS | PASS |
| MEDIUM → HIGH | Increased, crossed threshold | BLOCK | BLOCK |
| HIGH → CRITICAL | Increased within group | PASS | BLOCK |
| CRITICAL → HIGH | Decreased within group | PASS | PASS |
| CRITICAL → CRITICAL | Unchanged | PASS | PASS |

The default keeps repeat reviews focused on new threshold crossings. It can pass while a CRITICAL issue worsens. Reviewers who want that increase to stop the release can choose the strict file. Assign an owner and deadline to remaining severe issues under either policy.

## 4. Rank the review queue

`engine/prioritization.py` sorts by the tuple `(-severity_index, change_order, finding_key)`. Python compares the first value, then uses the next value only for a tie.

1. Higher current severity comes first. A known CRITICAL outranks a new HIGH.
2. At equal severity, new findings (0) come first, then increases (1), then unchanged or reduced severity (2). This draws attention to changes introduced in the candidate.
3. The identity tuple breaks remaining ties consistently across input orders.

These numbers specify order only. This heuristic uses no exposure, exploitability or training data. Future context can change the ranking function without touching policy. A blocker outside the first five still appears in the summary. `--details` adds all ranked rows, previous severities, change labels, warnings and blocking reasons to the original JSON.

## 5. Verify the contract

`gate.py` writes PASS (0) or BLOCK (1) to stdout. Any blocker triggers BLOCK. Invalid input yields ERROR (2) on stderr. A CI runner can use the process status directly.

The smallest regression test holds one key fixed and changes HIGH to CRITICAL. It checks PASS, no new entries, no blockers and the updated CRITICAL row in `existing`. Run it with `python -m unittest discover -s tests -v -k existing_high_to_critical`. The policy tests run the same transition with the strict switch enabled.

For n input rows and u unique keys, dictionary and set operations take O(n) expected time. Identity sorting and optional ranking each cost up to O(u log u). The indexes and results require O(u) additional space, plus O(n) for parsed input with bounded fields.

**Course connections.** Data Structures and Algorithms explains hashing, sets and sorting. Database Systems explains composite identity versus changing observations. Software Engineering covers module boundaries and regression tests. Operating Systems connects stdout, stderr and exit codes to CI. Secure coding covers rejecting ambiguous inputs before a decision.

## Trivy coverage before comparison

[The adapter](TRIVY.md) indexes every dependency target, even when it has zero findings. Both maps must match each other and the supplied inventory for external reports. A missing target is an input error. An absent advisory within a covered target is classified as no longer reported.

For b file bytes, t targets and n vulnerability records, parsing and hashing take O(b), normalized indexing takes O(n) expected time and sorted target output takes O(t log t). Storage is O(b + t + n) including the parsed report. Fix metadata is keyed by the same identity and affects neither ranking nor policy.
