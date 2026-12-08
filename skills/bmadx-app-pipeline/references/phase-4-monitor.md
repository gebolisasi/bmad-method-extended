# Phase 4: Live monitor and design canvas

BMad v7.x has no visual board of its own. This skill ships a local monitor in `scripts/monitor/`:
standard-library Python with no dependencies, read-only, reachable only from 127.0.0.1.

## Install

1. Copy `scripts/monitor/` to `tools/monitor/` in the project repo (so it is versioned with the
   project).
2. Run from the repo root:

   ```bash
   uv run --no-project python -I tools/monitor/serve_monitor.py
   ```

   Options: `--project-root`, `--tickets <folder>`, `--name "<app name>"`, `--port`, `--no-open`,
   `--interval 1.0`. Without options the monitor reads `bmadx.toml` (name, port) and finds the
   initiative from `core.active_initiative`, or the only `initiative-*` folder in the output folder.
3. Static snapshot (to attach or share): `build_monitor.py --open` writes
   `<output>/monitor/index.html`.
4. If the agent has a preview-server config (for example `.claude/launch.json` in Claude Code),
   register "monitor" and "app" there so the agent can open them.

## What the page shows

- `/`: **Mind map** or **Kanban** view (the choice is remembered by the browser).
  - Status chips act as filters: backlog, ready, in progress, review, done, dropped.
  - Mouse wheel zooms toward the cursor; + / − / Fit buttons; drag to pan.
  - Collapse or expand an epic's stories; "Expand all" / "Collapse all".
  - Click a node or card: detail panel (status summary + the .md file). Esc closes it.
  - `#1, #2, ...` = order of ready stories from `tickets.py` `ready_entries`.
  - `◆` = critical path (`longest_remaining_chain`), orange dot = in progress, red outline =
    blocked, dashed epic = not broken down yet.
- `/design`: a canvas of every HTML mockup (`*-mockup.html` next to a story or bug) and every image
  exported to `design.external_images_dir/<CODE>/`, grouped per story, zoomable and pannable.
- Updates arrive over Server-Sent Events whenever a file in the tickets folder changes (1 to 8 s,
  because status is re-read through `tickets.py`). Zoom, position, and the open panel are kept.

Status mapping (BMad board state → monitor): `backlog`/`planned` → backlog, or ready when listed
in `ready_entries`; `in-progress` (including a `blocked` plan) → in progress; `review` (including
`built` and `in-review` plans) → review; `done` → done; `dropped` → dropped.

## Resilience

The monitor depends on the JSON shape of `tickets.py`. If a BMad upgrade changes it, the page
shows the error and keeps the last map. Fix `collect()` in `build_monitor.py`; never edit
`tickets.py`.

## Checks

Open the monitor in a browser (the agent's browser tool if it has one), confirm the story count
matches `tickets.py status`, and send the user a screenshot. Commit
`chore(E1-S2): ticket monitor and design canvas` (or the code of the story that owns it).
