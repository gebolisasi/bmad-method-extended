"""Collect every design for the /design canvas of serve_monitor.py.

Two sources:
- HTML mockups: a `<ticket-file-name>-mockup.html` file next to a story or bug file (or the path in
  the ticket's `design` field);
- images exported from another design tool into `<images_dir>/<CODE>/`, for example
  `_bmad-output/design-images/E2-S1/1 Pick a category.png`.

Mockups are rendered in an iframe srcdoc, so a relative `<link rel="stylesheet" href="...">`
(for example to design/tokens.css) is inlined as a `<style>` block when the file lies inside the
project root.
"""

from __future__ import annotations

import re
from pathlib import Path

IMAGES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".svg": "image/svg+xml"}
LINK = re.compile(r"<link\b[^>]*\brel=[\"']?stylesheet[\"']?[^>]*>", re.I)
HREF = re.compile(r"\bhref=[\"']([^\"']+)[\"']", re.I)


def field(text: str, *names: str) -> str:
    """First non-empty frontmatter field among names (new names first, then older ones)."""
    for name in names:
        m = re.search(rf"^{name}:[ \t]*(.*)$", text, re.M)
        if m and m.group(1).strip().strip("\"'"):
            return m.group(1).strip().strip("\"'")
    return ""


def natural(path: Path) -> list:
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", path.name.lower())]


def inline_styles(html: str, base: Path, root: Path) -> str:
    """Replace local stylesheet links with the file's content so they still work in an iframe srcdoc."""

    def swap(m: re.Match) -> str:
        href = HREF.search(m.group(0))
        if not href or re.match(r"^[a-z]+:|^//", href.group(1), re.I):
            return m.group(0)  # external URLs (e.g. Google Fonts) stay as links
        target = (base / href.group(1)).resolve()
        if not (target.is_relative_to(root) and target.is_file()):
            return m.group(0)
        return f"<style>/* {href.group(1)} */\n{target.read_text(encoding='utf-8', errors='replace')}\n</style>"

    return LINK.sub(swap, html)


def collect_designs(tickets: Path, root: Path, images_dir: Path) -> list[dict]:
    pages = []
    root = root.resolve()
    for leaf in sorted(tickets.glob("*/tickets/*.md")):
        if leaf.stem.endswith("-plan") or not leaf.name.startswith(("story-", "bug-", "spike-")):
            continue
        text = leaf.read_text(encoding="utf-8", errors="replace")
        code = field(text, "code", "kode")
        design = field(text, "design", "desain")
        link = re.search(r"https?://\S+", design)
        mockup = leaf.with_name(f"{leaf.stem}-mockup.html")
        if not mockup.is_file() and design.endswith(".html") and not link:
            alt = (leaf.parent / design).resolve()
            mockup = alt if alt.is_file() and alt.is_relative_to(root) else mockup
        folder = images_dir / code if code else None
        images = sorted((p for p in folder.glob("*") if p.suffix.lower() in IMAGES), key=natural) if folder and folder.is_dir() else []
        if not (link or mockup.is_file() or images):
            continue
        html = mockup.read_text(encoding="utf-8", errors="replace") if mockup.is_file() else ""
        pages.append(
            {
                "code": code,
                "title": field(text, "title"),
                "link": link.group(0) if link else "",
                "file": mockup.name if mockup.is_file() else "",
                "html": inline_styles(html, mockup.parent, root) if html else "",
                "images": [{"name": p.stem, "src": f"/images/{code}/{p.name}?v={p.stat().st_mtime_ns}"} for p in images],
            }
        )
    pages.sort(key=lambda p: [int(n) for n in re.findall(r"\d+", p["code"])] or [0])
    return pages
