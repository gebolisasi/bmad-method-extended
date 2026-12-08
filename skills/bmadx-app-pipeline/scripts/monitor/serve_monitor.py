"""Live monitor of the epics and stories in a BMad v7.x ticket tree (mind map, kanban, design canvas).

One command, from the project repo root:

    uv run --no-project python -I tools/monitor/serve_monitor.py

A browser opens at http://127.0.0.1:<port> (port from `[tech].monitor_port` in bmadx.toml,
default 8765). The page updates itself, without reloading, whenever a file in the tickets folder
changes: story/bug `*.md`, plan `*-plan.md` (where BMad keeps status), `tickets.toml`, epic files,
or `*-mockup.html`. Expect 1 to 8 seconds, because status is re-read through `tickets.py status`
(the single source of truth). Stop with Ctrl+C.

On the page:
    Mind map | Kanban  choose the view (remembered by the browser)
    status chips       filter: click to hide/show a status, "All" restores
    mouse wheel        zoom toward the cursor (+ / - / Fit buttons in the map corner)
    drag the map       pan
    arrow on an epic   collapse/expand that epic's stories; "Expand all" / "Collapse all"
    click node/card    detail panel on the right: status summary + the .md file; Esc closes it
    #1, #2, ...        order of ready stories, straight from tickets.py ready_entries
    ◆ critical         story on the critical path (tickets.py longest_remaining_chain)
    orange dot         story (and its epic) in progress
    blue outline       story or epic open in the panel

Reachable only from 127.0.0.1, no login, no editing. Never modifies ticket files.

Options:
    --project-root <folder>  project root (default: search for _bmad/ from the working folder)
    --tickets <folder>       another tickets folder, e.g. a temporary copy for testing
    --name "<name>"          app name shown in titles
    --port 8765              another port if this one is taken
    --no-open                do not open a browser
    --interval 1.0           file check interval, seconds

Endpoints: / (page), /design, /design-data, /images/<CODE>/<file>, /events (SSE), /state (JSON),
/file/<path>.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import threading
import time
import traceback
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

# -I does not put the script folder on sys.path, so add it.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_monitor as bm  # noqa: E402
import designs  # noqa: E402

WATCH_SUFFIXES = {".md", ".toml", ".html"}
FILE_SUFFIXES = {".md", ".toml"}
PAGE_FILE = Path(__file__).resolve().with_name("monitor_page.html")
DESIGN_PAGE = PAGE_FILE.with_name("design_page.html")


class State:
    """Last state sent to the browser. version increases with every update."""

    def __init__(self) -> None:
        self.cond = threading.Condition()
        self.version = 0
        self.payload: dict = {"version": 0, "loading": True}

    def publish(self, payload: dict) -> None:
        with self.cond:
            self.version += 1
            payload["version"] = self.version
            self.payload = payload
            self.cond.notify_all()

    def snapshot(self) -> dict:
        with self.cond:
            return dict(self.payload)

    def wait_newer(self, version: int, timeout: float) -> dict | None:
        with self.cond:
            self.cond.wait_for(lambda: self.version > version, timeout=timeout)
            return dict(self.payload) if self.version > version else None


def scan(folder: Path) -> dict[str, tuple[int, int]]:
    """Fingerprint of the tickets folder: path -> (mtime_ns, size)."""
    out: dict[str, tuple[int, int]] = {}
    for p in folder.rglob("*"):
        if p.suffix in WATCH_SUFFIXES and p.is_file():
            try:
                st = p.stat()
            except OSError:
                continue
            out[str(p.relative_to(folder))] = (st.st_mtime_ns, st.st_size)
    return out


def diff(old: dict, new: dict) -> list[str]:
    return sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))


def refresh(state: State, cfg: bm.Config, changed: list[str]) -> None:
    started = time.monotonic()
    last = state.snapshot()
    try:
        data = bm.collect(cfg, href_prefix="/file/")
        parts = bm.render_parts(data)  # used for the problem list and summary numbers
        # The browser draws the mind map and kanban from `tree`; drop layout keys (_rows, _cy).
        tree = [{k: v for k, v in e.items() if not k.startswith("_")} for e in data["epics"]]
        payload = {
            "tree": tree,
            "ready_total": data["ready_total"],
            "problems": parts["problems"],
            "done": parts["done"],
            "total": parts["total"],
            "error": "",
        }
    except Exception as exc:  # tickets.py failed: show the error, keep the last map
        msg = str(exc) if isinstance(exc, RuntimeError) else traceback.format_exc()
        payload = {k: last.get(k, "") for k in ("tree", "ready_total", "problems", "done", "total")}
        payload["error"] = msg.strip()[:4000]
    payload["updated"] = datetime.now().strftime("%H:%M:%S")
    payload["changed"] = changed[:20]
    payload["took"] = round(time.monotonic() - started, 1)
    state.publish(payload)
    note = f" ({', '.join(changed[:3])}{' ...' if len(changed) > 3 else ''})" if changed else ""
    status = "FAILED" if payload["error"] else f"{payload.get('done')}/{payload.get('total')} done"
    print(f"[{payload['updated']}] refreshed in {payload['took']} s: {status}{note}", flush=True)


def watch(state: State, cfg: bm.Config, interval: float) -> None:
    tickets = cfg.tickets
    seen = scan(tickets)
    refresh(state, cfg, [])
    while True:
        time.sleep(interval)
        try:
            now = scan(tickets)
        except OSError:
            continue
        changed = diff(seen, now)
        if not changed:
            continue
        # Wait briefly until writing finishes (editors often write twice).
        time.sleep(0.4)
        now = scan(tickets)
        changed = diff(seen, now)
        seen = now  # taken before collect: changes made during collect are caught next round
        refresh(state, cfg, changed)


def make_handler(state: State, cfg: bm.Config):
    status = {k: list(v) for k, v in bm.STATUS.items()}
    # The name goes into HTML and JS strings; drop characters that could break either.
    app = html.escape(re.sub(r"[\"'`$\\<>]", "", cfg.name) or "App")
    images = cfg.images_dir.relative_to(cfg.root).as_posix() if cfg.images_dir.is_relative_to(cfg.root) else str(cfg.images_dir)

    def page() -> bytes:  # re-read on every request, so editing the page only needs a browser reload
        return (
            PAGE_FILE.read_text(encoding="utf-8")
            .replace("/*__STYLE__*/", bm.STYLE)
            .replace("__EXTRA__", json.dumps(bm.LEGEND_EXTRA))
            .replace("__STATUS__", json.dumps(status))
            .replace("__APP__", app)
            .encode("utf-8")
        )

    def design_page() -> bytes:
        return DESIGN_PAGE.read_text(encoding="utf-8").replace("__APP__", app).replace("__IMAGES__", html.escape(images)).encode("utf-8")

    root = cfg.tickets

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args) -> None:  # quiet
            pass

        def send_body(self, code: int, ctype: str, body: bytes) -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            path = unquote(urlsplit(self.path).path)
            if path in ("/", "/index.html"):
                self.send_body(200, "text/html; charset=utf-8", page())
            elif path == "/state":
                self.send_body(200, "application/json; charset=utf-8", json.dumps(state.snapshot(), ensure_ascii=False).encode("utf-8"))
            elif path == "/design":
                self.send_body(200, "text/html; charset=utf-8", design_page())
            elif path == "/design-data":
                data = designs.collect_designs(root, cfg.root, cfg.images_dir)
                self.send_body(200, "application/json; charset=utf-8", json.dumps(data, ensure_ascii=False).encode("utf-8"))
            elif path.startswith("/images/"):
                self.image(path[len("/images/"):])
            elif path == "/events":
                self.events()
            elif path.startswith("/file/"):
                self.file(path[len("/file/"):])
            else:
                self.send_body(404, "text/plain; charset=utf-8", b"Not found.")

        def file(self, rel: str) -> None:
            target = (root / rel).resolve()
            ok = target.is_relative_to(root) and target.suffix in FILE_SUFFIXES and target.is_file()
            if not ok:
                self.send_body(404, "text/plain; charset=utf-8", b"File not found.")
                return
            self.send_body(200, "text/plain; charset=utf-8", target.read_bytes())

        def image(self, rel: str) -> None:
            base = cfg.images_dir.resolve()
            target = (base / rel).resolve()
            ctype = designs.IMAGES.get(target.suffix.lower())
            if not (ctype and target.is_relative_to(base) and target.is_file()):
                self.send_body(404, "text/plain; charset=utf-8", b"File not found.")
                return
            self.send_body(200, ctype, target.read_bytes())

        def events(self) -> None:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "keep-alive")
            self.end_headers()
            self.close_connection = True
            try:
                current = state.snapshot()
                version = current.get("version", 0)
                if version:
                    self.send_event(current)
                while True:
                    newer = state.wait_newer(version, timeout=15)
                    if newer is None:
                        self.wfile.write(b": ping\n\n")
                        self.wfile.flush()
                        continue
                    version = newer["version"]
                    self.send_event(newer)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
                return

        def send_event(self, payload: dict) -> None:
            data = json.dumps(payload, ensure_ascii=False)
            self.wfile.write(f"data: {data}\n\n".encode("utf-8"))
            self.wfile.flush()

    return Handler


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows consoles (cp1252) cannot print ◆ or non-Latin letters
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project-root", type=Path, help="project root (default: search for _bmad/ from the working folder)")
    ap.add_argument("--tickets", type=Path, help="tickets folder (default: the active initiative's ticket tree)")
    ap.add_argument("--name", help="app name shown in titles")
    ap.add_argument("--port", type=int, help="port (default: [tech].monitor_port in bmadx.toml, or 8765)")
    ap.add_argument("--no-open", action="store_true", help="do not open a browser")
    ap.add_argument("--interval", type=float, default=1.0, help="file check interval, seconds")
    args = ap.parse_args()

    try:
        cfg = bm.load_config(args.project_root, args.tickets, args.name)
    except RuntimeError as exc:
        sys.exit(str(exc))
    if not (cfg.tickets / "tickets.toml").is_file():
        sys.exit(f"Not a tickets folder (no tickets.toml): {cfg.tickets}")
    port = args.port or cfg.port

    state = State()
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(state, cfg))
    except OSError as exc:
        sys.exit(f"Port {port} is not available ({exc}). Try another --port.")
    server.daemon_threads = True

    threading.Thread(target=watch, args=(state, cfg, args.interval), daemon=True).start()
    url = f"http://127.0.0.1:{port}/"
    print(f"Monitor for {cfg.name} running at {url}", flush=True)
    print(f"Watching {cfg.tickets}. Ctrl+C to stop.", flush=True)
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
