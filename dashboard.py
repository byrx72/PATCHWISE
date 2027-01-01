"""Generate a static, local review from synthetic examples and keep SQLite history."""
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import sqlite3
import webbrowser

from engine.comparison import analyze
from engine.policy import load_policy
from engine.prioritization import prioritize
from engine.reports import LEVELS, finding_key, load_report
from gate import REASONS, compare

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "reports"
DB = OUT / "history.sqlite3"
SAMPLES = ROOT / "examples"


def save(db, label, result):
    body = json.dumps(result, sort_keys=True)
    key = sha256((label + "|" + body).encode()).hexdigest()
    with closing(sqlite3.connect(db)) as con, con:
        con.execute("""CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY, fingerprint TEXT UNIQUE NOT NULL,
            label TEXT NOT NULL, created TEXT NOT NULL, body TEXT NOT NULL)""")
        con.execute("""INSERT INTO runs(fingerprint,label,created,body)
                       VALUES(?,?,?,?) ON CONFLICT(fingerprint) DO NOTHING""",
                    (key, label, datetime.now(timezone.utc).isoformat(timespec="seconds"), body))


def history(db=DB):
    with closing(sqlite3.connect(db)) as con:
        rows = con.execute("SELECT id,label,created,body FROM runs ORDER BY id DESC LIMIT 20")
        return [dict(id=i, label=name, created=date, result=json.loads(body))
                for i, name, date, body in rows]


def run_count(db=DB):
    """Count saved comparisons without loading the recent results or their bodies."""
    with closing(sqlite3.connect(db)) as con:
        return con.execute("SELECT count(*) FROM runs").fetchone()[0]


def decision_counts(db=DB):
    """Count the full archive, independent of the recent history display limit."""
    with closing(sqlite3.connect(db)) as con:
        return dict(con.execute("""
            SELECT json_extract(body, '$.decision') AS decision, count(*)
            FROM runs GROUP BY decision ORDER BY decision
        """))


def finding_history(db, key):
    """Look up one finding_key in import order within the demo scope."""
    # Blockers repeat candidate rows. An absent row describes the baseline only.
    with closing(sqlite3.connect(db)) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute("""
            WITH sections(name) AS (VALUES ('new'), ('existing'), ('no_longer_reported'))
            SELECT r.id, r.label, r.created, json_extract(r.body, '$.decision') AS decision,
                   s.name AS status,
                   CASE WHEN s.name != 'no_longer_reported'
                        THEN json_extract(f.value, '$.version') END AS version,
                   CASE WHEN s.name != 'no_longer_reported'
                        THEN json_extract(f.value, '$.severity') END AS severity
            FROM runs AS r, sections AS s, json_each(r.body, '$.' || s.name) AS f
            WHERE json_extract(f.value, '$.target') = ?
              AND json_extract(f.value, '$.ecosystem') = ?
              AND json_extract(f.value, '$.package') = ?
              AND json_extract(f.value, '$.advisory') = ?
            ORDER BY r.id
        """, key)
        return [dict(row) for row in rows]


def sample_runs(db):
    main = load_report(SAMPLES / "main.json")
    for label, name in (("Proposed change", "pull-request"), ("After update", "after-fix")):
        save(db, label, compare(main, load_report(SAMPLES / (name + ".json"))))
    return history(db)


def badge(decision):
    icon = "check" if decision == "PASS" else "stop"
    return f'<b class="badge {escape(decision)}">{symbol(icon)}{escape(decision)}</b>'


def symbol(name):
    return f'<svg aria-hidden="true"><use href="#{name}"/></svg>'


def policy_details(policy):
    def levels(group):
        return " / ".join(level for level in LEVELS if level in group) or "None"

    switches = (("New findings in the group", policy.block_new),
                ("Severity rises into the group", policy.block_threshold_crossings),
                ("Severity rises within the group", policy.block_increases_within_group))
    rules = "".join(f'<li>{label} <strong>{"Block" if enabled else "Allow"}</strong></li>'
                    for label, enabled in switches)
    return f"""<details class="policy">
        <summary>{symbol('sliders')}<strong>Release policy</strong>
        <span>Blocking group <b>{levels(policy.blocking_severities)}</b></span>
        <span>Warnings <b>{levels(policy.warning_severities)}</b></span>{symbol('chevron')}</summary>
        <ul>{rules}</ul><small>Loaded from <code>config/policy.json</code></small>
        </details>"""


def finding_row(row, change, impact, rank=None, previous_version=None):
    version = escape(row["version"])
    if previous_version and previous_version != row["version"]:
        version = f'{escape(previous_version)} → {version}'
    severity = escape(row["severity"])
    number = f'<td class="rank">{rank}</td>' if rank is not None else ""
    return f"""<tr>{number}<td><code>{escape(row["advisory"])}</code></td>
        <td><strong>{escape(row["package"])}</strong> <code>{version}</code>
        <small>{escape(row["ecosystem"])} · {escape(row["target"])}</small></td>
        <td><b class="level {severity}">{severity}</b></td>
        <td>{change}</td><td>{impact}</td></tr>"""


def findings_table(label, rows, ranked=False):
    if not rows:
        return '<p class="empty">No findings reported.</p>'
    columns = ("Advisory", "Dependency", "Severity", "Change", "Policy")
    if ranked:
        columns = ("Rank", *columns)
    headings = "".join(f'<th scope="col">{column}</th>' for column in columns)
    return f"""<small class="hint">Scroll sideways or focus the table and use the arrow keys.</small>
        <div class="scroll" tabindex="0" role="region" aria-label="{escape(label)}">
        <table><thead><tr>{headings}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"""


def blocker(reason):
    return f'<strong class="blocker">Blocker</strong><small>{escape(REASONS[reason])}</small>'


def review_queue(run):
    rows = []
    for rank, item in enumerate(run["priority"], 1):
        previous = run["baseline"].get(finding_key(item.row))
        change = "New"
        if previous:
            description = ("Severity unchanged" if item.change == "unchanged" else
                           f'{item.change.capitalize()} from {escape(item.previous_severity)}')
            change = f'Existing<small>{description}</small>'
        impact = "Review"
        if item.block_reason:
            impact = blocker(item.block_reason)
        elif item.warning:
            impact = '<strong class="warning">Warning</strong>'
        rows.append(finding_row(item.row, change, impact, rank,
                                previous["version"] if previous else None))
    return findings_table("Working copy by priority", rows, ranked=True)


def absent_table(result):
    rows = [finding_row(row, "Absent", "Verify coverage") for row in result["no_longer_reported"]]
    if not rows:
        return ""
    return ('<h3>Absent from candidate</h3>'
            '<p>These values come from the baseline. Verify coverage before closing an issue.</p>'
            + findings_table("Absent baseline findings", rows))


def preview_card(run):
    result = run["result"]
    decision = result["decision"]
    header = f"""<header><div><h2>Working copy <span>Preview</span></h2>
        <code>demo/candidate.json <em>vs</em> examples/main.json</code></div>
        {badge(decision)}</header>"""
    if decision == "ERROR":
        return f"""<article>{header}<p>Cannot compare reports. Check the candidate, baseline,
            matching scopes, examples and policy, then rebuild the dashboard.</p></article>"""

    total = len(run["priority"])
    warnings = sum(item.warning for item in run["priority"])
    metrics = (("Open findings", total), ("New", len(result["new"])),
               ("Existing", len(result["existing"])), ("Absent", len(result["no_longer_reported"])),
               ("Blockers", len(result["blockers"])), ("Warnings", warnings))
    counts = "".join(f'<div><dt>{title}</dt><dd>{value}</dd></div>' for title, value in metrics)
    if decision == "BLOCK":
        action = "Resolve the blockers, test the changes and rerun the check."
    elif total:
        action = "No blockers. Review the remaining findings in priority order."
    else:
        action = "No open findings. Confirm scan coverage before release."
    return f"""<article>{header}<dl>{counts}</dl>{policy_details(run["policy"])}
        <h3>Review queue</h3><p>{action}</p>{review_queue(run)}{absent_table(result)}</article>"""


def saved_card(run):
    result = run["result"]
    label = escape(run["label"])
    created = datetime.fromisoformat(run["created"]).astimezone(timezone.utc)
    reasons = {finding_key(row): row["reason"] for row in result["blockers"]}
    rows = []
    for group in ("new", "existing"):
        for row in result[group]:
            reason = reasons.get(finding_key(row))
            rows.append(finding_row(row, group.capitalize(), blocker(reason) if reason else "No block"))
    return f"""<details class="saved">
        <summary>{badge(result["decision"])}<strong>{label}</strong>
        <span>{len(rows)} open · {len(reasons)} blocking</span>
        <small>Run {escape(str(run["id"]))} · {created:%d %b %Y · %H:%M UTC}</small>{symbol("chevron")}</summary>
        {findings_table("Saved findings for " + run["label"], rows)}{absent_table(result)}</details>"""


def render(runs):
    preview = "".join(preview_card(r) for r in runs if r["id"] == "preview")
    saved = "".join(saved_card(r) for r in runs if r["id"] != "preview")
    content = f"""{preview}<section id="history"><h2>{symbol("history")}Saved examples</h2>
        <p>Fictional comparisons with main. The preview stays out of history.</p>
        <div class="archive">{saved or '<p>No saved examples.</p>'}</div></section>"""
    return (ROOT / "dashboard.html").read_text(encoding="utf-8").replace("<!--RUNS-->", content)


def current_runs(db=DB, candidate=None):
    preview = dict(id="preview", label="Working copy", created="demo/candidate.json")
    try:
        policy = load_policy()
        baseline = load_report(SAMPLES / "main.json")
        active = load_report(candidate or ROOT / "demo" / "candidate.json")
        analysis = analyze(baseline, active, policy)
        preview.update(result=analysis.as_result(), policy=policy, baseline=baseline[1],
                       priority=prioritize(analysis.findings))
    except (OSError, ValueError, RecursionError):
        preview["result"] = {"decision": "ERROR"}
    saved = history(db) if Path(db).exists() else []
    return [preview, *saved]


def build(db=None):
    db = DB if db is None else Path(db)
    db.parent.mkdir(exist_ok=True)
    page = db.parent / "index.html"
    try:
        sample_runs(db)
    except (OSError, ValueError, RecursionError):
        # Replace any earlier PASS even if a shared input prevented sample import.
        page.write_text(render([dict(id="preview", result={"decision": "ERROR"})]), encoding="utf-8")
        raise
    page.write_text(render(current_runs(db)), encoding="utf-8")
    return page


if __name__ == "__main__":
    import sys
    page = build()
    print("Open", page)
    if "--open" in sys.argv:
        webbrowser.open(page.as_uri())
