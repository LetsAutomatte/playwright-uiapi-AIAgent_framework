"""Bring the client's answers from the returned Excel sheet back into clarifications-client.md.

    python tools/import_answers.py <answered.xlsx> <clarifications-client.md>

Rows are matched by the "#" column (Q-01 ...). An option letter ("A") is expanded to the full
option text ("A. Stays locked until ..."), free text is kept as written. The Comments column is
copied too. Questions whose answer is still empty stay open and are listed. Plain code, no AI.
"""

import re
import sys
from datetime import date
from pathlib import Path

from openpyxl import load_workbook


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def clean(text) -> str:
    return " ".join(str(text or "").split()).replace("|", "/")


def expand_answer(answer: str, options: str) -> str:
    """'A' -> 'A. <option text>' using the Options cell of the sheet."""
    letters = re.fullmatch(r"\s*([A-Za-z])(?:\s*(?:[,/&]|and)\s*([A-Za-z]))*\s*", answer)
    if not letters:
        return answer  # free text: keep as written
    wanted = [x.upper() for x in re.findall(r"[A-Za-z]", answer)]
    found = {}
    for line in str(options or "").splitlines():
        m = re.match(r"\s*([A-Z])[.)]\s*(.+)", line.strip())
        if m:
            found[m.group(1)] = f"{m.group(1)}. {m.group(2).strip()}"
    return "; ".join(found.get(w, w) for w in wanted)


def main(xlsx: str, md_path: str) -> None:
    ws = load_workbook(xlsx, data_only=True)["Questions"]
    head = [c.value for c in ws[1]]
    answers = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        d = dict(zip(head, row))
        if d.get("#"):
            answers[str(d["#"]).strip()] = d

    path = Path(md_path)
    lines = path.read_text(encoding="utf-8").splitlines()
    header = next(split_row(l) for l in lines if l.strip().startswith("|"))
    ans_i, com_i = header.index("Client answer"), header.index("Comments")

    answered, open_ids, unknown = [], [], set(answers)
    out = []
    for line in lines:
        cells = split_row(line) if line.strip().startswith("|") else []
        qid = cells[0] if cells else ""
        if re.fullmatch(r"Q-\d+", qid) and qid in answers:
            unknown.discard(qid)
            d = answers[qid]
            text = clean(d.get("Client answer"))
            if text:
                cells[ans_i] = expand_answer(text, d.get("Options"))
                cells[com_i] = clean(d.get("Comments"))
                answered.append(qid)
            else:
                open_ids.append(qid)
            line = "| " + " | ".join(cells) + " |"
        elif re.fullmatch(r"Q-\d+", qid):
            open_ids.append(qid)
        out.append(line)

    note = f"Answers imported {date.today():%Y-%m-%d} from {Path(xlsx).name}: {len(answered)} answered, {len(open_ids)} open."
    # Drop earlier import notes and the old "Status as of ... open, ... answered" line, then add the new note.
    out = [l for l in out if not l.startswith(("Answers imported", "Status as of"))]
    out.insert(1, "\n" + note)
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(note)
    if open_ids:
        print("still open:", ", ".join(open_ids))
    if unknown:
        print("in the Excel sheet but not in the markdown (ignored):", ", ".join(sorted(unknown)))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
