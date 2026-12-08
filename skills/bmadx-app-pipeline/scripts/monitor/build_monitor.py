"""Build a static mind-map snapshot of the epics and stories in a BMad v7.x ticket tree.

Reads the ticket tree (tickets.toml + status from `_bmad/method/scripts/tickets.py status`) and
writes one static HTML file: the app as the root, epics as branches, stories as leaves, coloured by
status. Never modifies any ticket file.

For the live monitor (the page updates itself when ticket files change) use serve_monitor.py.
This file also provides load_config(), collect(), and render_parts(), which that server uses.

Configuration is discovered from the project root (the folder holding `_bmad/` or `bmadx.toml`):
- app name: `--name`, then `[project].name` in bmadx.toml, then the initiative title;
- tickets folder: `--tickets`, then `<output>/<initiative>/tickets`, with the initiative taken from
  `[bmad].initiative` in bmadx.toml, `core.active_initiative` in `_bmad/custom/config.user.toml`,
  or the only `initiative-*` / `program-*` folder in the output folder.

Usage (static snapshot), from the repo root:
    uv run --no-project python -I tools/monitor/build_monitor.py          # write the HTML
    uv run --no-project python -I tools/monitor/build_monitor.py --open   # write, then open it
"""

from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
import sys
import tomllib
import webbrowser
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# Monitor status -> (label, fill, border, ink). Order = column order.
STATUS = {
    "backlog": ("backlog", "#eef0f3", "#c9ced6", "#3b4250"),
    "ready": ("ready", "#dbeafe", "#93b4ea", "#1e3a8a"),
    "in_progress": ("in progress", "#fdefc8", "#e2b74a", "#7a4b05"),
    "review": ("review", "#ece6fd", "#b4a3ef", "#4c2a9e"),
    "done": ("done", "#d9f3df", "#86cf98", "#14532d"),
    "dropped": ("dropped", "#f5f5f5", "#d4d4d4", "#8a8a8a"),
}
ORDER = list(STATUS)


@dataclass
class Config:
    root: Path
    output: Path
    tickets: Path
    name: str
    port: int
    images_dir: Path

    @property
    def tickets_py(self) -> Path:
        return self.root / "_bmad" / "method" / "scripts" / "tickets.py"


def read_toml(path: Path) -> dict:
    if not path.is_file():
        return {}
    with path.open("rb") as f:
        return tomllib.load(f)


def pick(d: dict, *keys: str, default=""):
    """First present key. New field names first, then the older ones (kode, fase, jenis, desain)."""
    for k in keys:
        if k in d and d[k] not in (None, ""):
            return d[k]
    return default


def find_root(start: Path) -> Path:
    start = start.resolve()
    for p in (start, *start.parents):
        if (p / "_bmad").is_dir() or (p / "bmadx.toml").is_file():
            return p
    return start


def _initiative_title(folder: Path) -> str:
    own = folder / f"{folder.name}.md"
    if own.is_file():
        m = re.search(r"^title:\s*[\"']?(.+?)[\"']?\s*$", own.read_text(encoding="utf-8", errors="replace"), re.M)
        if m:
            return m.group(1)
    return ""


def load_config(project_root: Path | None = None, tickets: Path | None = None, name: str | None = None) -> Config:
    root = find_root(project_root or Path.cwd())
    prof = read_toml(root / "bmadx.toml")
    core = read_toml(root / "_bmad" / "config.toml").get("core", {})
    user = read_toml(root / "_bmad" / "custom" / "config.user.toml").get("core", {})
    bmad, project = prof.get("bmad", {}), prof.get("project", {})

    out_name = bmad.get("output_folder") or core.get("output_folder") or "_bmad-output"
    output = Path(str(out_name).replace("{project-root}", str(root)))
    output = output if output.is_absolute() else root / output

    initiative = ""
    if tickets is None:
        initiative = bmad.get("initiative") or user.get("active_initiative") or ""
        if not initiative and project.get("slug") and (output / f"initiative-{project['slug']}").is_dir():
            initiative = f"initiative-{project['slug']}"
        if not initiative:
            found = sorted(p.name for p in output.glob("*") if p.is_dir() and p.name.startswith(("initiative-", "program-")))
            if len(found) == 1:
                initiative = found[0]
            elif found:
                raise RuntimeError(
                    f"More than one initiative in {output}: {', '.join(found)}. Set core.active_initiative "
                    "through the bmad skill, fill [bmad].initiative in bmadx.toml, or pass --tickets."
                )
            else:
                raise RuntimeError(f"No initiative-* folder in {output}. Run Phase 0 first, or pass --tickets.")
        tickets = output / initiative / "tickets"

    app = name or project.get("name") or _initiative_title(tickets.parent) or initiative or tickets.parent.name
    port = int(prof.get("tech", {}).get("monitor_port") or 8765)
    images = prof.get("design", {}).get("external_images_dir")
    images_dir = (root / images) if images else (output / "design-images")
    return Config(root=root, output=output, tickets=tickets.resolve(), name=str(app), port=port, images_dir=images_dir)


def run_status(cfg: Config) -> dict:
    """Run `tickets.py status`; RuntimeError on failure."""
    if not cfg.tickets_py.is_file():
        raise RuntimeError(f"tickets.py not found at {cfg.tickets_py}. Install BMad Method v7.x first (Phase 0).")
    proc = subprocess.run(
        ["uv", "run", str(cfg.tickets_py), "--project-root", str(cfg.root), "status", str(cfg.tickets)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=cfg.root,
    )
    out = (proc.stdout or "").strip()
    if not out:
        raise RuntimeError(f"tickets.py returned nothing:\n{proc.stderr}")
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        raise RuntimeError(f"tickets.py output is not JSON:\n{out[:500]}\n{proc.stderr}") from None


def status_of(row: dict, ready: set[str]) -> str:
    # tickets.py already maps plan statuses to board states: built/in-review -> review, blocked -> in-progress.
    state = row.get("state", "backlog")
    if state == "done":
        return "done"
    if state == "review":
        return "review"
    if state == "in-progress":
        return "in_progress"
    if state == "dropped":
        return "dropped"
    return "ready" if row.get("ref") in ready else "backlog"  # backlog / planned


def collect(cfg: Config, href_prefix: str | None = None) -> dict:
    """Read the ticket tree. href_prefix goes in front of file paths relative to the tickets folder."""
    tickets = cfg.tickets
    if href_prefix is None:
        href_prefix = (
            Path("..", tickets.relative_to(cfg.output)).as_posix() + "/" if tickets.is_relative_to(cfg.output) else tickets.as_uri() + "/"
        )
    status = run_status(cfg)
    # ready_entries is already in BMad build order (epic order in tickets.toml, then story table order).
    ready_order = [str(r) for r in status.get("ready_entries", [])]
    ready = set(ready_order)
    critical = {str(r) for r in status.get("longest_remaining_chain", [])}
    rows = {(t["epic"], int(t["id"])): t for t in status.get("tickets", []) if "epic" in t and "id" in t}

    epics = []
    code_of: dict[tuple[str, str], str] = {}  # (epic id, story id) -> code, for `after`
    for order, e in enumerate(read_toml(tickets / "tickets.toml").get("epic", [])):
        slug = e["slug"]
        eid = str(e.get("id", ""))
        ecode = pick(e, "code", "kode", default=f"E{eid}")
        entries = read_toml(tickets / slug / "tickets" / "tickets.toml").get("entry", [])
        stories = []
        for s in entries:
            row = rows.get((slug, int(s["id"])), {})
            st = status_of(row, ready)
            ref = str(row.get("ref", f"{eid}.{s['id']}"))
            file = row.get("file", "")
            code = pick(s, "code", "kode", default=f"{ecode}-S{s['id']}")
            code_of[(eid, str(s["id"]))] = code
            # `after` from tickets.py: a number = story in the same epic, "9.1" = epic 9 story 1
            after = [a if isinstance(a, str) and "." in a else f"{eid}.{a}" for a in row.get("after", s.get("after", []))]
            stories.append(
                {
                    "code": code,
                    "_after": after,
                    "title": s.get("title", row.get("title", "")),
                    "phase": str(pick(s, "phase", "fase")),
                    "kind": pick(s, "kind", "jenis"),
                    "hitl": bool(row.get("hitl", s.get("hitl", False))),
                    "status": st,
                    # priority 1, 2, ... only for ready stories; the order comes from tickets.py, not the monitor
                    "priority": ready_order.index(ref) + 1 if st == "ready" and ref in ready else 0,
                    "critical": ref in critical and st not in ("done", "dropped"),
                    "blocked": row.get("status") == "blocked" or bool(row.get("blocked_at")),
                    "blocked_reason": row.get("blocked_reason", ""),
                    "href": f"{href_prefix}{slug}/tickets/{file}" if file else "",
                }
            )
        epics.append(
            {
                "code": ecode,
                "title": e.get("title", slug),
                "phase": str(pick(e, "phase", "fase")),
                "order": order,  # build order of the epic (row in tickets.toml)
                "href": f"{href_prefix}{slug}/{slug}.md",
                "stories": stories,
            }
        )
    for e in epics:
        for s in e["stories"]:
            s["after"] = [code_of.get(tuple(str(a).split(".", 1)), str(a)) for a in s.pop("_after")]
    epics.sort(key=lambda e: int("".join(c for c in e["code"] if c.isdigit()) or 0))
    return {"name": cfg.name, "epics": epics, "problems": status.get("problems", []), "ready_total": len(ready_order)}


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def clip(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def render_parts(data: dict) -> dict:
    """Mind-map HTML pieces: svg, legend, problems, plus summary numbers."""
    epics = data["epics"]
    row_h, box_h, gap = 34, 26, 18
    x_root, w_root = 16, 170
    x_epic, w_epic = 236, 270
    x_story, w_story = 566, 430
    y0 = 24

    # Layout: one row per story; an epic without stories still gets one row.
    y = y0
    for e in epics:
        n = max(1, len(e["stories"]))
        e["_rows"] = [y + i * row_h for i in range(n)]
        e["_cy"] = (e["_rows"][0] + e["_rows"][-1]) / 2 + box_h / 2
        y += n * row_h + gap
    height = y - gap + y0
    width = x_story + w_story + 16
    root_cy = height / 2

    all_stories = [s for e in epics for s in e["stories"]]
    done_total = sum(s["status"] == "done" for s in all_stories)
    counts = {k: sum(s["status"] == k for s in all_stories) for k in ORDER}
    name = data.get("name", "")

    parts: list[str] = []
    line = "#b8bec8"

    # Root
    rh = 64
    parts.append(
        f'<g><rect x="{x_root}" y="{root_cy - rh / 2}" width="{w_root}" height="{rh}" rx="10" fill="#1f2937"/>'
        f'<text x="{x_root + w_root / 2}" y="{root_cy - 4}" text-anchor="middle" class="root">{esc(clip(name, 18))}</text>'
        f'<text x="{x_root + w_root / 2}" y="{root_cy + 16}" text-anchor="middle" class="rootsub">'
        f"{done_total}/{len(all_stories)} stories done</text></g>"
    )

    for e in epics:
        cy = e["_cy"]
        ns = len(e["stories"])
        nd = sum(s["status"] == "done" for s in e["stories"])
        # root -> epic edge
        x1, x2 = x_root + w_root, x_epic
        parts.append(
            f'<path d="M{x1} {root_cy} C{x1 + 30} {root_cy} {x2 - 30} {cy} {x2} {cy}" fill="none" stroke="{line}" stroke-width="1.25"/>'
        )
        eh = 46
        ey = cy - eh / 2
        dashed = ' stroke-dasharray="5 4"' if ns == 0 else ""
        prog = (nd / ns) if ns else 0
        sub = f"{nd}/{ns} done" if ns else "not broken down"
        title = f'{e["code"]} · {e["title"]}'
        working = sum(s["status"] == "in_progress" for s in e["stories"])
        work_dot = (
            f'<circle class="pulse" cx="{x_epic + w_epic - 14}" cy="{ey + 14}" r="5" fill="#f59e0b">'
            f"<title>{working} stories in progress</title></circle>"
            if working
            else ""
        )
        parts.append(
            f'<a href="{esc(e["href"])}" target="_blank"><g class="node" data-code="{esc(e["code"])}" data-status="{nd}/{ns}"><title>{esc(title)} ({esc(e["phase"])})</title>'
            f'<rect x="{x_epic}" y="{ey}" width="{w_epic}" height="{eh}" rx="8" fill="#ffffff" stroke="#6b7280" stroke-width="1.25"{dashed}/>'
            f'<text x="{x_epic + 12}" y="{ey + 19}" class="epic">{esc(clip(title, 34))}</text>'
            f'<text x="{x_epic + 12}" y="{ey + 36}" class="sub">{esc(sub)}</text>'
            f'<rect x="{x_epic + w_epic - 92}" y="{ey + 29}" width="80" height="6" rx="3" fill="#e5e7eb"/>'
            f'<rect x="{x_epic + w_epic - 92}" y="{ey + 29}" width="{80 * prog:.1f}" height="6" rx="3" fill="#16a34a"/>'
            f"{work_dot}</g></a>"
        )

        if ns == 0:
            continue
        for s, ry in zip(e["stories"], e["_rows"]):
            label, fill, stroke, ink = STATUS[s["status"]]
            sy = ry + box_h / 2
            x1, x2 = x_epic + w_epic, x_story
            parts.append(
                f'<path class="edge" data-edge="{esc(s["code"])}" d="M{x1} {cy} C{x1 + 26} {cy} {x2 - 26} {sy} {x2} {sy}" fill="none" stroke="{line}" stroke-width="1"/>'
            )
            sw = "2" if s["blocked"] else "1"
            sc = "#dc2626" if s["blocked"] else stroke
            strike = ' text-decoration="line-through"' if s["status"] == "dropped" else ""
            tags = [s["kind"]] if s["kind"] else []
            if s["phase"] and s["phase"] != "MVP":
                tags.append(f'phase {s["phase"]}')
            tip = f'{s["code"]} {s["title"]}\nStatus: {label}'
            tip += "\nBuild supervised by a human (HITL)" if s["hitl"] else "\nBuild may run unattended"
            if s["blocked"]:
                tip += f'\nBlocked: {s["blocked_reason"]}'
            if tags:
                tip += "\n" + " · ".join(tags)
            body = (
                f'<g class="node" data-code="{esc(s["code"])}" data-status="{s["status"]}{"!" if s["blocked"] else ""}"><title>{esc(tip)}</title>'
                f'<rect x="{x_story}" y="{ry}" width="{w_story}" height="{box_h}" rx="6" fill="{fill}" stroke="{sc}" stroke-width="{sw}"/>'
                f'<text x="{x_story + 10}" y="{ry + 17}" class="code" fill="{ink}">{esc(s["code"])}</text>'
                f'<text x="{x_story + 66}" y="{ry + 17}" class="story" fill="{ink}"{strike}>{esc(clip(s["title"], 46))}</text>'
                + (
                    f'<circle class="pulse" cx="{x_story + w_story - 14}" cy="{ry + box_h / 2}" r="4.5" fill="#f59e0b"/>'
                    f'<text x="{x_story + w_story - 26}" y="{ry + 17}" text-anchor="end" class="tag work" fill="{ink}">in progress</text>'
                    if s["status"] == "in_progress"
                    else f'<text x="{x_story + w_story - 10}" y="{ry + 17}" text-anchor="end" class="tag" fill="{ink}">{esc(" · ".join(tags[:2]))}</text>'
                )
                + "</g>"
            )
            parts.append(f'<a href="{esc(s["href"])}" target="_blank">{body}</a>' if s["href"] else body)

    legend = "".join(
        f'<span class="chip" style="background:{STATUS[k][1]};border-color:{STATUS[k][2]};color:{STATUS[k][3]}">'
        f"{STATUS[k][0]} · {counts[k]}</span>"
        for k in ORDER
        if counts[k] or k != "dropped"
    )
    problems = data.get("problems") or []
    prob_html = ""
    if problems:
        items = "".join(f"<li>{esc(json.dumps(p, ensure_ascii=False))}</li>" for p in problems)
        prob_html = f'<details class="problems"><summary>{len(problems)} problems in the ticket tree</summary><ul>{items}</ul></details>'

    svg = (
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Epic and story mind map of {esc(name)}">'
        + "".join(parts)
        + "</svg>"
    )
    return {
        "svg": svg,
        "legend": legend,
        "problems": prob_html,
        "done": done_total,
        "total": len(all_stories),
        "epics": len(epics),
    }


LEGEND_EXTRA = (
    '<span class="chip blocked">red outline = blocked</span>'
    '<span class="chip" style="border-style:dashed;color:#6b7280">dashed epic = not broken down</span>'
)

STYLE = """
 body{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;margin:0;padding:24px;background:#f7f8fa;color:#1f2937}
 h1{font-size:20px;margin:0 0 4px}
 .meta{color:#6b7280;font-size:13px;margin-bottom:14px}
 .legend{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:16px}
 .chip{border:1px solid;border-radius:999px;padding:3px 10px;font-size:12.5px}
 .chip.blocked{background:#fff;border:2px solid #dc2626;color:#dc2626}
 .wrap{background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:12px;overflow-x:auto}
 svg{width:100%;min-width:900px;height:auto;display:block}
 svg text{font-size:13px}
 .root{fill:#fff;font-size:16px;font-weight:700}
 .rootsub{fill:#d1d5db;font-size:12px}
 .epic{fill:#111827;font-weight:600}
 .sub{fill:#6b7280;font-size:12px}
 .code{font-weight:600;font-size:12.5px}
 .story{font-size:12.5px}
 .tag{font-size:11px;opacity:.8}
 a .node{cursor:pointer} a:hover .node rect:first-of-type{filter:brightness(.96)}
 .problems{margin-top:12px;font-size:13px;color:#b91c1c}
 .tag.work{font-weight:600;opacity:1}
 .pulse{transform-box:fill-box;transform-origin:center;animation:pulse 1.4s ease-in-out infinite}
 @keyframes pulse{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.6);opacity:.45}}
"""


def render(data: dict) -> str:
    """Complete static HTML page (snapshot)."""
    p = render_parts(data)
    now = datetime.now().strftime("%d %b %Y %H:%M")
    name = esc(data.get("name", ""))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Monitor · {name}</title>
<style>{STYLE}</style></head><body>
<h1>Epics and stories · {name}</h1>
<div class="meta">Static snapshot built {esc(now)} from the BMad ticket tree. For a page that updates itself run <code>uv run --no-project python -I tools/monitor/serve_monitor.py</code>. Click a node to open its file.</div>
<div class="legend">{p["legend"]}{LEGEND_EXTRA}</div>
<div class="wrap">{p["svg"]}</div>
{p["problems"]}
</body></html>
"""


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows consoles (cp1252) cannot print ◆ or non-Latin letters
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project-root", type=Path, help="project root (default: search for _bmad/ from the working folder)")
    ap.add_argument("--tickets", type=Path, help="tickets folder (default: the active initiative's ticket tree)")
    ap.add_argument("--name", help="app name shown in titles")
    ap.add_argument("--out", type=Path, help="output HTML file (default: <output>/monitor/index.html)")
    ap.add_argument("--open", action="store_true", help="open the result in a browser")
    args = ap.parse_args()
    try:
        cfg = load_config(args.project_root, args.tickets, args.name)
        data = collect(cfg)
    except RuntimeError as exc:
        sys.exit(str(exc))
    out = args.out or (cfg.output / "monitor" / "index.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(data), encoding="utf-8")
    n = sum(len(e["stories"]) for e in data["epics"])
    print(f"Wrote {out}: {len(data['epics'])} epics, {n} stories.")
    if args.open:
        webbrowser.open(out.resolve().as_uri())


if __name__ == "__main__":
    main()
