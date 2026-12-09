"""Turn a Word requirements document into one Markdown file per story.

    python tools/import_requirements.py --from "Spec.docx" --out ../toolshop-demo/requirements/toolshop-spec

Result:
    <out>/source/Spec.docx      copy of the original (never changed)
    <out>/context.md            shared background: scope, conventions, open questions, out of scope ...
    <out>/stories/REQ-01.md     one file per story (headings like "REQ-01 Product overview")

Plain code, no AI: the agents later read these files. Headings that look like
"REQ-01 ...", "CX-04 ..." or "NFR-02 ..." start a story. Bullets under "Acceptance
criteria" are numbered AC1, AC2 ... so questions and tests can cite them.
"""

import argparse
import re
import shutil
from pathlib import Path

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

STORY_HEADING = re.compile(r"^((?:REQ|CX|NFR|US|FR)-\d+)\s+(.+)$")
TRACE_HEADER = ["ID", "Title", "Priority", "Level", "Suite"]
SKIP_SECTIONS = ("traceability", "approval")  # not useful as shared background


def table_to_markdown(table: Table) -> tuple[list[list[str]], str]:
    rows = []
    for row in table.rows:
        cells, seen = [], set()
        for cell in row.cells:
            if cell._tc in seen:  # merged cells repeat the same cell object
                continue
            seen.add(cell._tc)
            cells.append(cell.text.strip().replace("\n", " / ").replace("|", "\\|"))
        rows.append(cells)
    if not rows:
        return rows, ""
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    lines = ["| " + " | ".join(rows[0]) + " |", "|" + " --- |" * width]
    lines += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return rows, "\n".join(lines)


def read_blocks(doc):
    """Yield (kind, text_or_table) in reading order."""
    for child in doc.element.body.iterchildren():
        tag = child.tag.split("}")[1]
        if tag == "p":
            p = Paragraph(child, doc)
            text = p.text.strip()
            if not text:
                continue
            style = p.style.name
            if style == "Title":
                yield "title", text
            elif style.startswith("Heading"):
                yield "h" + style.split()[-1], text
            elif "List" in style:
                yield "li", text
            else:
                yield "p", text
        elif tag == "tbl":
            yield "table", Table(child, doc)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--from", dest="source", required=True, help="the .docx file")
    parser.add_argument("--out", required=True, help="folder to write into")
    args = parser.parse_args()

    source, out = Path(args.source), Path(args.out)
    doc = Document(source)

    context: list[str] = []
    stories: dict[str, dict] = {}
    suites: dict[str, dict] = {}
    target = context  # list that receives the current block
    current_story = None
    in_ac = False
    ac_count = 0

    for kind, content in read_blocks(doc):
        if kind == "title":
            context.append(f"# {content}\n")
            target, current_story = context, None
        elif kind == "h1":
            in_ac = False
            current_story = None
            if any(word in content.lower() for word in SKIP_SECTIONS):
                target = []  # dropped (the traceability table is read separately below)
            else:
                target = context
                target.append(f"\n## {content}\n")
        elif kind == "h2":
            in_ac = False
            match = STORY_HEADING.match(content)
            if match:
                story_id, title = match.groups()
                current_story = {"id": story_id, "title": title, "lines": []}
                stories[story_id] = current_story
                target = current_story["lines"]
                ac_count = 0
            else:
                current_story = None
                if target is not context and not any(w in content.lower() for w in SKIP_SECTIONS):
                    target = context
                target.append(f"\n### {content}\n")
        elif kind.startswith("h"):
            target.append(f"\n{'#' * (int(kind[1:]) + 1)} {content}\n")
        elif kind == "li":
            if in_ac:
                ac_count += 1
                target.append(f"- AC{ac_count}. {content}")
            else:
                target.append(f"- {content}")
        elif kind == "p":
            in_ac = current_story is not None and content.lower().rstrip(":") == "acceptance criteria"
            if in_ac:
                ac_count = 0
            target.append(f"\n{content}\n" if not in_ac else f"\n**{content}**\n")
        elif kind == "table":
            rows, markdown = table_to_markdown(content)
            if rows and rows[0] == TRACE_HEADER:
                for row in rows[1:]:
                    suites[row[0]] = {"priority": row[2], "level": row[3], "suite": row[4]}
            elif markdown:
                target.append("\n" + markdown + "\n")

    (out / "stories").mkdir(parents=True, exist_ok=True)
    (out / "source").mkdir(exist_ok=True)
    if not (out / "source" / source.name).exists():
        shutil.copy2(source, out / "source" / source.name)

    (out / "context.md").write_text("\n".join(context).strip() + "\n", encoding="utf-8")
    for story_id, story in stories.items():
        info = suites.get(story_id)
        header = [f"# {story_id} {story['title']}", ""]
        if info:
            header.append(f"Suite (from traceability table): {info['suite']} · Priority {info['priority']} · Level {info['level']}")
        header.append(f"Source: {source.name}")
        body = "\n".join(story["lines"]).strip()
        (out / "stories" / f"{story_id}.md").write_text("\n".join(header) + "\n\n" + body + "\n", encoding="utf-8")

    print(f"{len(stories)} stories written to {out / 'stories'}; shared background in {out / 'context.md'}")


if __name__ == "__main__":
    main()
