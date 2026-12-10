"""Export scenario files to ONE Excel test case sheet (standard deliverable for every client).

Usage:  python tools/export_scenarios.py <client-project>/scenarios/<doc> [out.xlsx]
Default output: <client-project>/scenarios/<doc>/exports/test-cases.xlsx
Sheets: Test cases (one row per scenario), Coverage (one row per requirement item), Summary.
The columns "Review" and "Reviewer comment" are for the person; "Automation" is filled later by the automation step.
"""
import re
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

COLUMNS = ["ID", "Layer", "Module", "Story", "Type", "Title", "Priority", "Tag", "Status", "Source",
           "Preconditions", "Data", "Steps", "Expected", "Pending because",
           "Review", "Reviewer comment", "Automation"]
WIDTHS = [8, 7, 18, 9, 10, 40, 8, 18, 10, 28, 35, 28, 55, 55, 35, 12, 30, 14]


def field(block: str, name: str) -> str:
    """Text after 'Name:' up to the next known field line (multi-line safe)."""
    stop = r"(?:Type|Source|Pending because|Preconditions|Data|Uses API for|Steps|Expected):"
    m = re.search(rf"(?ms)^{name}:[ \t]*(.*?)(?=^{stop}|\Z)", block)
    return m.group(1).strip() if m else ""


def read_scenarios(root: Path):
    rows = []
    for layer in ("ui", "api"):
        for f in sorted((root / layer).glob("*/*.md")):
            for block in re.split(r"(?m)^### (?=S-\d+)", f.read_text(encoding="utf-8"))[1:]:
                head, _, body = block.partition("\n")
                sid, _, title = head.partition(" ")
                meta = re.search(r"(?m)^Type:\s*(\w+).*?Tag:\s*([\w, ]+?)\s*\|\s*Priority:\s*(\w+)\s*\|\s*Status:\s*(\w+)", body)
                typ, tag, prio, status = meta.groups()
                data = field(body, "Data")
                api_use = field(body, "Uses API for")
                if api_use:
                    data = (data + "\n" if data else "") + "Uses API for: " + api_use
                rows.append([sid, layer.upper(), f.parent.name, f.stem, typ, title.strip(), prio, tag, status,
                             field(body, "Source"), field(body, "Preconditions"), data,
                             field(body, "Steps"), field(body, "Expected"), field(body, "Pending because"),
                             "", "", "Not started"])
    rows.sort(key=lambda r: int(r[0][2:]))
    return rows


def read_coverage(root: Path):
    rows = []
    for f in sorted((root / "coverage").glob("*.md")):
        for line in f.read_text(encoding="utf-8").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if line.startswith("|") and len(cells) == 3 and cells[0] != "Item" and not set(line.replace("|", "").replace(" ", "")) <= set("-:"):
                rows.append([f.stem] + cells)
    return rows


def style_header(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = w
        c = ws.cell(1, i)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="305496")
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions


def export(root: Path, out: Path):
    scenarios, coverage = read_scenarios(root), read_coverage(root)
    wb = Workbook()
    ws = wb.active
    ws.title = "Test cases"
    ws.append(COLUMNS)
    for r in scenarios:
        ws.append(r)
    style_header(ws, WIDTHS)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    dv = DataValidation(type="list", formula1='"Approved,Rejected,Needs change"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"P2:P{len(scenarios) + 1}")

    cv = wb.create_sheet("Coverage")
    cv.append(["Story", "Item", "Source", "Covered by"])
    for r in coverage:
        cv.append(r)
    style_header(cv, [10, 60, 35, 40])
    for row in cv.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")

    sm = wb.create_sheet("Summary")
    sm.append(["Story", "Layer", "Total", "READY", "PENDING", "Smoke"])
    keys = sorted({(r[3], r[1]) for r in scenarios})
    for story, layer in keys:
        sel = [r for r in scenarios if r[3] == story and r[1] == layer]
        sm.append([story, layer, len(sel), sum(r[8] == "READY" for r in sel),
                   sum(r[8] == "PENDING" for r in sel), sum("smoke" in r[7] for r in sel)])
    sm.append(["TOTAL", "", len(scenarios), sum(r[8] == "READY" for r in scenarios),
               sum(r[8] == "PENDING" for r in scenarios), sum("smoke" in r[7] for r in scenarios)])
    style_header(sm, [12, 8, 8, 8, 10, 8])
    sm.cell(sm.max_row, 1).font = Font(bold=True)

    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    print(f"{len(scenarios)} test cases, {len(coverage)} coverage rows -> {out}")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    root = Path(sys.argv[1])
    export(root, Path(sys.argv[2]) if len(sys.argv) == 3 else root / "exports" / "test-cases.xlsx")
