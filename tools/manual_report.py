"""Build the manual test report from the manual runner's result files.

Usage:  python tools/manual_report.py <client-project>/manual-runs/<doc>/<run>
Reads:  <run>/results/S-nnn.json   and the scenarios in <client-project>/scenarios/<doc>/
Writes: <run>/manual-test-report.xlsx  (sheets: Summary, Results, Failures and observations)
        <run>/report.md                (short plain-text version)
Plain code, no AI. The run folder must be <client-project>/manual-runs/<doc>/<run>.
"""
import json
import sys
from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from export_scenarios import read_scenarios, style_header  # same folder (tools/)

RESULTS = ["Pass", "Fail", "Observed", "Blocked", "Not run"]
FILL = {"Pass": "C6EFCE", "Fail": "FFC7CE", "Observed": "FFEB9C", "Blocked": "D9D9D9", "Not run": "FFFFFF"}


def build(run: Path):
    doc = run.parent.name
    project = run.parent.parent.parent
    scenarios = read_scenarios(project / "scenarios" / doc)
    results = {}
    for f in sorted((run / "results").glob("S-*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        results[data["id"]] = data

    rows, problems = [], []
    for s in scenarios:
        r = results.get(s[0])
        if r is None:
            continue
        if r["result"] not in RESULTS:
            problems.append(f"{s[0]}: unknown result {r['result']}")
        if s[8] == "PENDING" and r["result"] in ("Pass", "Fail"):
            problems.append(f"{s[0]}: PENDING scenario must be Observed, not {r['result']}")
        if s[8] == "READY" and r["result"] == "Observed":
            problems.append(f"{s[0]}: READY scenario cannot be Observed")
        rows.append([s[0], s[1], s[2], s[3], s[4], s[5], s[6], s[7], s[8], r["result"], r.get("actual", ""),
                     r.get("evidence", ""), "\n".join(r.get("locators", [])), r.get("notes", ""),
                     r.get("duration_s", ""), "", ""])
    unknown = set(results) - {s[0] for s in scenarios}
    if unknown:
        problems.append(f"results without a scenario: {sorted(unknown)}")

    wb = Workbook()
    sm = wb.active
    sm.title = "Summary"
    sm.append(["Run", run.name])
    sm.append(["Document", doc])
    sm.append([])
    sm.append(["Result"] + sorted({r[1] for r in rows}) + ["Total"])
    layers = sorted({r[1] for r in rows})
    for res in RESULTS:
        counts = [sum(1 for r in rows if r[9] == res and r[1] == lay) for lay in layers]
        sm.append([res] + counts + [sum(counts)])
    sm.append(["Total"] + [sum(1 for r in rows if r[1] == lay) for lay in layers] + [len(rows)])
    sm.column_dimensions["A"].width = 14

    cols = ["ID", "Layer", "Module", "Story", "Type", "Title", "Priority", "Tag", "Scenario status", "Result",
            "Actual result", "Evidence", "Locators", "Notes", "Duration (s)", "Defect id", "Decision"]
    ws = wb.create_sheet("Results")
    ws.append(cols)
    for r in rows:
        ws.append(r)
    style_header(ws, [8, 7, 18, 9, 10, 40, 8, 18, 12, 10, 60, 22, 45, 30, 10, 12, 20])
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        row[9].fill = PatternFill("solid", fgColor=FILL.get(row[9].value, "FFFFFF"))
        row[9].font = Font(bold=True)

    fx = wb.create_sheet("Failures and observations")
    fx.append(["ID", "Result", "Title", "Expected (from scenario)", "Actual result", "Evidence", "Defect id", "Decision"])
    sc_expected = {s[0]: s[13] for s in scenarios}
    for r in rows:
        if r[9] in ("Fail", "Observed", "Blocked"):
            fx.append([r[0], r[9], r[5], sc_expected.get(r[0], ""), r[10], r[11], "", ""])
    style_header(fx, [8, 10, 40, 50, 60, 22, 12, 22])
    for row in fx.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")

    out = run / "manual-test-report.xlsx"
    wb.save(out)

    c = Counter(r[9] for r in rows)
    lines = [f"# Manual test report: {doc} / {run.name}", "",
             f"Scenarios run: {len(rows)} of {len(scenarios)}", "",
             "| Result | Count |", "| --- | --- |"]
    lines += [f"| {res} | {c.get(res, 0)} |" for res in RESULTS]
    bad = [r for r in rows if r[9] == "Fail"]
    if bad:
        lines += ["", "## Failures (possible defects)"] + [f"- {r[0]} {r[5]}: {r[10]}" for r in bad]
    obs = [r for r in rows if r[9] == "Observed"]
    if obs:
        lines += ["", f"## Observed ({len(obs)} pending scenarios): confirm these as expected results"]
        lines += [f"- {r[0]} {r[5]}: {r[10]}" for r in obs]
    blk = [r for r in rows if r[9] == "Blocked"]
    if blk:
        lines += ["", "## Blocked"] + [f"- {r[0]} {r[5]}: {r[13] or r[10]}" for r in blk]
    (run / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"{len(rows)} results -> {out}")
    print(dict(c))
    for p in problems:
        print(" -", p)
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(build(Path(sys.argv[1]).resolve()))
