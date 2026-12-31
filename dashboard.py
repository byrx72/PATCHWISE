"""Generate a static, local review from synthetic examples and keep SQLite history."""
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import sqlite3
import webbrowser

from gate import compare, load_report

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


def render(runs):
    cards = []
    for run in runs:
        r = run["result"]
        decision = escape(r["decision"])
        remedy = ("Review each blocking advisory, choose a corrected version and run the check again."
                  if decision == "BLOCK" else
                  "No new blockers. Review any remaining findings separately.")
        if decision == "ERROR":
            cards.append('<article><header><h2>Working copy</h2><b class="BLOCK">ERROR</b></header>'
                         '<p>Check the candidate file and its scope. No decision is available.</p></article>')
            continue
        counts = "".join(f'<div><strong>{len(r[key])}</strong>{title}</div>'
                         for key, title in (("new", "New"), ("existing", "Existing"),
                                            ("no_longer_reported", "Absent"), ("blockers", "Blockers")))
        rows = []
        for group, name in (("new", "New"), ("existing", "Existing"),
                            ("no_longer_reported", "Absent")):
            for row in r[group]:
                cells = (name, row["advisory"], row["package"] + " " + row["version"],
                         row["severity"], row["target"])
                rows.append("<tr>" + "".join("<td>" + escape(x) + "</td>" for x in cells) + "</tr>")
        cards.append(f"""<article><header><h2>{escape(run['label'])}</h2>
        <b class="{decision}">{decision}</b></header><p>{remedy}</p>
        <div class="counts">{counts}</div><div class="scroll" tabindex="0" role="region"
        aria-label="Findings for {escape(run['label'])}"><table>
        <thead><tr><th>Change</th><th>Advisory</th><th>Dependency</th><th>Severity</th><th>Target</th></tr></thead>
        <tbody>{''.join(rows)}</tbody></table></div>
        <footer>Run {run['id']} &nbsp; / &nbsp; {escape(run['created'])}</footer></article>""")
    return (ROOT / "dashboard.html").read_text(encoding="utf-8").replace("<!--RUNS-->", "".join(cards))


def current_runs():
    runs = history()
    try:
        active = compare(load_report(SAMPLES / "main.json"), load_report(ROOT / "demo" / "candidate.json"))
        runs.insert(0, dict(id="preview", label="Working copy", created="demo/candidate.json", result=active))
    except (OSError, ValueError, RecursionError):
        runs.insert(0, dict(id="preview", label="Working copy", created="demo/candidate.json",
                            result=dict(decision="ERROR", new=[], existing=[], blockers=[], no_longer_reported=[])))
    return runs


def build():
    OUT.mkdir(exist_ok=True)
    page = OUT / "index.html"
    sample_runs(DB)
    page.write_text(render(current_runs()), encoding="utf-8")
    return page


if __name__ == "__main__":
    import sys
    page = build()
    print("Open", page)
    if "--open" in sys.argv:
        webbrowser.open(page.as_uri())
