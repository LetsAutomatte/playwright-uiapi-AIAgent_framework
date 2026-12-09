"""Render the Mermaid diagrams in Markdown files to PNG and SVG images.

    python tools/render_flows.py [--svg] <folder-or-md-file> [...]

For every ```mermaid block in a .md file, writes <md folder>/flows/<md name>-<n>.png (and .svg with --svg)
(named after the block's `%% title:` line when present). Uses Playwright, which is already
installed; mermaid.js is loaded from a CDN, so internet is needed. No AI involved.
"""

import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BLOCK = re.compile(r"```mermaid\s*\n(.*?)```", re.DOTALL)
TITLE = re.compile(r"^%%\s*title:\s*(.+)$", re.MULTILINE)
MERMAID_URL = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs"


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "diagram"


def main(args: list[str]) -> int:
    want_svg = "--svg" in args
    paths = [a for a in args if a != "--svg"]
    files = []
    for arg in paths:
        p = Path(arg)
        files += sorted(p.rglob("*.md")) if p.is_dir() else [p]
    jobs = []  # (md file, number, title, code)
    for md in files:
        # Images from an earlier run of this same file would be out of date: remove them first.
        for old in (md.parent / "flows").glob(f"{md.stem}-*"):
            if old.suffix in (".png", ".svg"):
                old.unlink()
        for n, code in enumerate(BLOCK.findall(md.read_text(encoding="utf-8")), start=1):
            title = TITLE.search(code)
            jobs.append((md, n, title.group(1).strip() if title else f"diagram {n}", code.strip()))
    if not jobs:
        print("no mermaid diagrams found")
        return 0

    failures = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.set_content(
            f'<script type="module">import m from "{MERMAID_URL}";'
            'm.initialize({startOnLoad:false, theme:"default"}); window.mermaid = m;</script>'
        )
        page.wait_for_function("window.mermaid !== undefined", timeout=30000)
        shot = browser.new_page(device_scale_factor=2)
        for md, n, title, code in jobs:
            out = md.parent / "flows"
            out.mkdir(exist_ok=True)
            name = f"{md.stem}-{n}-{slug(title)}"
            try:
                svg = page.evaluate("async ([id, c]) => (await window.mermaid.render(id, c)).svg", [f"d{n}", code])
            except Exception as error:  # noqa: BLE001 - report which diagram has bad syntax
                failures += 1
                print(f"FAILED {md} diagram {n} ({title}): {str(error).splitlines()[0]}")
                continue
            if want_svg:
                (out / f"{name}.svg").write_text(svg, encoding="utf-8")
            shot.set_content(f'<body style="margin:16px;background:white">{svg}</body>')
            shot.locator("svg").first.screenshot(path=str(out / f"{name}.png"))
            print(f"ok  {out / (name + '.png')}")
        browser.close()
    print(f"{len(jobs) - failures} rendered, {failures} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
