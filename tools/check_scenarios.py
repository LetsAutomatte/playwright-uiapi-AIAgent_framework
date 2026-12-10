"""Check scenario files against the kit standard (docs/CLIENT_PROJECT_STRUCTURE.md).

Usage:  python tools/check_scenarios.py <client-project>/scenarios/<doc>
Exit code 0 = no problems, 1 = problems found. Plain code, no AI.
"""
import collections
import re
import sys
from pathlib import Path

GROUPS = {"Positive", "Negative", "Boundary", "Edge cases", "Security"}
TYPES = {"Positive", "Negative", "Boundary", "Edge", "Security"}


def check(root: Path) -> int:
    ids = collections.Counter()
    problems = []
    rows = []
    for layer in ("ui", "api"):
        for f in sorted((root / layer).glob("*/*.md")):
            text = f.read_text(encoding="utf-8")
            story, module = f.stem, f.parent.name
            extra = set(re.findall(r"(?m)^## (.+)$", text)) - GROUPS
            if extra:
                problems.append(f"{layer}/{module}/{story}: non-standard headings {sorted(extra)}")
            if not re.search(r"(?m)^Status: (DRAFT|APPROVED)", text):
                problems.append(f"{layer}/{module}/{story}: file has no 'Status: DRAFT|APPROVED' line")
            for block in re.split(r"(?m)^### (?=S-\d+)", text)[1:]:
                sid = re.match(r"(S-\d+)", block).group(1)
                ids[sid] += 1
                meta = re.search(r"(?m)^Type:.*$", block)
                m = meta and re.search(
                    r"Type:\s*(\w+).*Level:\s*(\w+).*Tag:\s*([\w, ]+?)\s*\|.*Priority:\s*(P\d).*Status:\s*(\w+)",
                    meta.group(0))
                if not m:
                    problems.append(f"{sid}: bad 'Type | Level | Tag | Priority | Status' line")
                    continue
                typ, level, tag, _prio, status = m.groups()
                if typ not in TYPES:
                    problems.append(f"{sid}: unknown Type {typ}")
                if level.lower() != layer:
                    problems.append(f"{sid}: Level {level} but file is in {layer}/")
                if "smoke" in tag and "regression" not in tag:
                    problems.append(f"{sid}: smoke without regression")
                if status not in ("READY", "PENDING"):
                    problems.append(f"{sid}: Status {status} (use READY or PENDING)")
                if not re.search(r"(?m)^Source:\s*\S", block):
                    problems.append(f"{sid}: no Source")
                if status == "PENDING" and not re.search(r"(?mi)^Pending because", block):
                    problems.append(f"{sid}: PENDING without 'Pending because'")
                if not re.search(r"(?m)^Expected", block):
                    problems.append(f"{sid}: no Expected")
                if len(re.findall(r"(?m)^\d+\. ", block)) > 8:
                    problems.append(f"{sid}: more than 8 steps")
                rows.append((story, layer, typ, status, "smoke" in tag))
    dups = [i for i, c in ids.items() if c > 1]
    if dups:
        problems.append(f"duplicate ids: {dups}")
    for f in sorted((root / "coverage").glob("*.md")):
        for line in f.read_text(encoding="utf-8").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            is_row = line.startswith("|") and len(cells) >= 3 and not set(line.replace("|", "").replace(" ", "")) <= set("-:")
            if is_row and cells[0] != "Item" and not cells[-1]:
                problems.append(f"coverage/{f.name}: empty 'Covered by' for '{cells[0][:50]}'")
    print(f"scenarios: {len(rows)} | unique ids: {len(ids)}")
    print("by layer:", dict(collections.Counter(r[1] for r in rows)))
    print("by type:", dict(collections.Counter(r[2] for r in rows)))
    print("status:", dict(collections.Counter(r[3] for r in rows)), "| smoke:", sum(r[4] for r in rows))
    print("PROBLEMS:" if problems else "no problems found")
    for p in problems:
        print(" -", p)
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(check(Path(sys.argv[1])))
