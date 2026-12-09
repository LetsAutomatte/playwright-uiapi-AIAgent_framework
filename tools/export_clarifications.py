"""Export the client clarification sheet (a Markdown table) to Excel.

    python tools/export_clarifications.py <clarifications-client.md> <out.xlsx>

Sheet "Questions": one row per question, grouped by Feature, sorted by priority inside each
feature. Text wraps, the header row is frozen, the Client answer and Comments columns are
left empty and highlighted for the client. Plain code, no AI.
"""

import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

WIDTHS = {"#": 7, "Feature": 22, "Question": 48, "Options": 42, "Our recommendation": 30,
          "Why it matters": 34, "Affects": 14, "Priority": 11, "Client answer": 38, "Comments": 30}
PRIORITY_RANK = {"blocker": 0, "high": 1, "normal": 2}
PRIORITY_FILL = {"blocker": "F8CBAD", "high": "FFE699", "normal": "E2EFDA"}


def split_row(line: str) -> list[str]:
    return [c.strip().replace("<br>", "\n") for c in line.strip().strip("|").split("|")]


def read_table(path: Path) -> tuple[list[str], list[list[str]]]:
    header, rows = None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if not text.startswith("|"):
            continue
        if set(text.replace("|", "").replace(" ", "")) <= {"-", ":"}:
            continue
        cells = split_row(text)
        if header is None:
            header = cells
        else:
            rows.append(cells + [""] * (len(header) - len(cells)))
    if header is None:
        sys.exit("no table found in " + str(path))
    return header, rows


def main(source: str, target: str) -> None:
    header, rows = read_table(Path(source))
    feature_i, priority_i = header.index("Feature"), header.index("Priority")

    # Keep feature order of first appearance; inside a feature sort by priority (stable).
    feature_order: dict[str, int] = {}
    for row in rows:
        feature_order.setdefault(row[feature_i], len(feature_order))
    rows.sort(key=lambda r: (feature_order[r[feature_i]], PRIORITY_RANK.get(r[priority_i].lower(), 3)))

    wb = Workbook()
    ws = wb.active
    ws.title = "Questions"
    ws.append(header)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="2F5496")
        cell.alignment = Alignment(wrap_text=True, vertical="center")

    answer_cols = {header.index(h) for h in ("Client answer", "Comments") if h in header}
    thin, thick = Side(style="thin", color="BFBFBF"), Side(style="medium", color="2F5496")
    previous_feature = None
    for row in rows:
        ws.append(row)
        r = ws.max_row
        new_feature = row[feature_i] != previous_feature
        previous_feature = row[feature_i]
        for c, cell in enumerate(ws[r]):
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            cell.border = Border(left=thin, right=thin, bottom=thin, top=thick if new_feature else thin)
            if c in answer_cols:
                cell.fill = PatternFill("solid", fgColor="FFFFE0")
        fill = PRIORITY_FILL.get(row[priority_i].lower())
        if fill:
            ws.cell(r, priority_i + 1).fill = PatternFill("solid", fgColor=fill)

    for i, name in enumerate(header, start=1):
        ws.column_dimensions[get_column_letter(i)].width = WIDTHS.get(name, 24)
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions

    out = Path(target)
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    print(f"written {out} ({len(rows)} questions)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
