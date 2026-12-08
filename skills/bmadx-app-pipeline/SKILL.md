---
name: bmadx-app-pipeline
description: >-
  Build a new app from scratch on BMad Method v7.2.x with a fixed pipeline: a PRD as the source of
  truth, an epic and story ticket tree with stable codes (E1-S1), a live ticket monitor (mind map,
  kanban, design canvas), HTML mockups approved before code, human-in-the-loop (HITL) server steps
  written as runbooks, and per-story builds through automatic deploy. Use when the user wants to
  start a new app project, write a PRD and break it into epics and stories, set up a BMad ticket
  dashboard or monitor, design screens as HTML mockups per story, or continue the next phase from
  a handover file.
license: Apache-2.0 (see LICENSE.txt)
compatibility: >-
  Any agent that supports Agent Skills (Claude Code, Codex, Antigravity, Cursor, Gemini CLI, ...).
  Needs git, Node.js 22+, and uv (Python 3.11+) for BMad Method v7.2.x and the monitor scripts.
metadata:
  version: "1.1.0"
  bmad-method: "7.2.1"
---

# bmadx-app-pipeline

This skill walks an agent through seven phases on top of BMad Method. BMad provides the agents
(John, Sofia, Amelia, Sally, Winston), the ticket tree, and `tickets.py`. This skill adds
conventions, a monitor, a design workflow, HITL runbooks, and an approval rhythm on top. It does
not replace any BMad skill: it calls them.

## Start here

1. Look for `bmadx.toml` at the repo root.
   - Missing: new project. Copy `assets/bmadx.toml`, fill it in with the user (ask only for empty
     values you cannot infer), then start **Phase 0**.
   - Present: read it, then read the newest handover file in `docs.handover_dir`. Continue the
     phase recorded there.
2. Read `references/working-rules.md` once per session. Those rules apply to every phase.
3. Read only the reference file for the phase at hand (table below). Do not load them all.
4. If this agent is not Claude Code, read `references/agents-and-tools.md` for tool equivalents
   (browser, parallel work, how to invoke skills).

## Phases

| Phase | Output | Reference | BMad skill called |
| --- | --- | --- | --- |
| 0 Setup | repo, BMad v7.2.x installed, active initiative, `bmadx.toml` | `references/phase-0-setup.md` | `bmad` (setup) |
| 1 PRD | 9-section PRD, every open question decided | `references/phase-1-prd.md` | `bmad-agent-pm` |
| 2 Epics | epic layer in the ticket tree | `references/phase-2-3-tickets.md` | `bmad-agent-po` |
| 3 Stories | full MVP stories, later phases per policy | `references/phase-2-3-tickets.md` | `bmad-agent-po` |
| 4 Monitor | live monitor and design canvas running | `references/phase-4-monitor.md` | (this skill's scripts) |
| 5 Design | design system and mockup rules | `references/phase-5-design.md` | `bmad-agent-ux-designer` (optional) |
| 6 Infra | walking skeleton live, HITL runbooks | `references/phase-6-infra-hitl.md` | `bmad-agent-architect` (optional) |
| 7 Build | story by story until MVP | `references/phase-7-build.md` | `bmad-build`, `bmad-code-review` |

Normal order: 0 → 1 → 2 → 3 → 4 → 5 → 6 → 7. Phases 4, 5, and 6 may be done as the first E1
stories (recommended: E1-S1 design system, E1-S2 repo and monitor, E1-S3 live walking skeleton).
One session is ideally one phase, or one epic in Phase 3, or one story in Phase 7.

## Approval gates

The agent never moves to the next phase on its own. Every phase ends with:

1. A list of coded decisions (U1, K1, S1, ...) that the user approved.
2. The automatic checks passing (see **Checks** in each phase file).
3. A commit following the message patterns in `references/working-rules.md`.
4. A handover file from `assets/templates/handover.md`.

## Ticket tree checks (every time tickets change)

```bash
uv run _bmad/method/scripts/tickets.py status <tickets-folder>
uv run _bmad/method/scripts/tickets.py next <tickets-folder>
uv run _bmad/method/scripts/spec_lint.py --help   # then run it on new stories as its help says
```

Any non-empty `problems`, `drift`, `order_conflict`, `undeclared_after`, or `unpinned_after` must
be fixed before committing. This skill's extra fields (`code`, `phase`, `kind`, `design`) must not
cause problems; if they do, tell the user and set `extensions.toml_only = true` in `bmadx.toml`
(see `references/critique-and-decisions.md`, item C3).

## Example

`references/example-drivequiz.md` holds a complete fictional example (a PWA for driving-licence
theory test practice): a filled profile, PRD summary, epic map, one story, one plan with K
decisions, one bug, and a handover. Use it for shape, not content.

## What this skill does not do

- It never runs server steps, identity-provider consoles, DNS, or secrets. The agent writes the
  runbook; the user runs it.
- It never installs a different BMad version without permission, and never edits `_bmad/` by hand.
- It never marks a story `done`. Only the user declares a story done after HITL passes.
