# Critique of the original scheme and the skill's design decisions

This skill grew out of one real project built with BMad v7.2.0, a single agent (Claude Code), and
a PRD kept in an external document service. The table records the weaknesses of that original
scheme and what this skill changes. Codes use C so they do not clash with the K decision codes in
story plans.

| Code | Original scheme | Problem | In this skill |
| --- | --- | --- | --- |
| C1 | Every epic, including phase 2, was broken into full stories up front for a complete mind map. | Later-phase stories were written before the MVP produced any data, so they went stale and needed rewriting. This departs from BMad's "thin epics until inception" principle. | Default `breakdown = "mvp-full"`: MVP epics in full, later-phase epics as one placeholder entry with `refine = true` that still shows on the monitor. The old way stays available as `all-upfront`. |
| C2 | The PRD lived only in one agent's document service; the repo held a pointer. | Other agents (Codex, Antigravity) cannot read the PRD; PRD history is not in git. | Default `prd_location = "repo"`. External stays possible, registered as a BMad v7.2.1 knowledge source. |
| C3 | Extra fields (code, phase, kind, design) in frontmatter and toml. | Not documented by BMad; a newer version may reject or overwrite them. | Fields are declared in `[extensions]`; the ticket tree check runs on every change; `toml_only` is the fallback if frontmatter rejects them. |
| C4 | The monitor's status mapping did not name `built`, `in-review`, and `blocked` explicitly. | `bmad-build` stops at `built`; without a clear mapping a story could seem to vanish from the review column. | The full mapping is written in Phase 4 and in the monitor code. |
| C5 | The monitor hard-coded the initiative name and the app name. | Not reusable. | The monitor reads `bmadx.toml`, `core.active_initiative`, or the sole initiative; name and port are options. |
| C6 | Server steps lived in a separate plan document, written only after every story was split, then run through another assistant. | Infrastructure problems surfaced late; the runbook was separate from the code and not in git. | Walking skeleton live in the first epic; runbooks in `docs/runbook/` per story, written while the story is built. A brief for another assistant stays optional. |
| C7 | Every push to main deployed straight to production, with no staging. | One bad commit reaches users immediately. | Without staging: a post-deploy smoke test and a rollback script are required, plus a backup restore test before the MVP. |
| C8 | Every proposal was approved one at a time. | Good for control, slow for dozens of small proposals. | Default `approvals = "by-risk"`; low-risk items may be approved as a group. `per-item` stays available. |
| C9 | Design tokens were copied by hand into each mockup and the app CSS. | Mockups and the app drift apart. | One `design/tokens.css` imported by mockups and the app. |
| C10 | Designs started in a quota-limited design tool, then moved to HTML mockups midway. | Two design sources and image-copying chores. | HTML mockups from day one; other tools only through PNG exports into a per-story folder. |
| C11 | Machine-specific rules (how to push, credentials) were mixed with project rules. | They do not apply on other machines or agents. | General rules only: never ask for tokens in the terminal, use the existing credential helper. |
| C12 | The BMad version was not recorded in the repo. | Another device or teammate could install a different version and break the ticket tree. | `bmad.version` in `bmadx.toml`, checked in Phase 0 with `npx bmad-method status`. |
| C13 | Requirements were not checked automatically. | Ambiguous requirements reached the build. | EARS format and `spec_lint.py` (BMad v7.2.0+) run when stories are written. |
| C14 | "Done" was checked only by the owner in production. | Right as the final gate, but without a pre-HITL checklist the owner kept finding things a machine could have caught. | A "Checks before asking for HITL" list in Phase 7. |

## Kept because they proved useful

- Ticket codes like `E1-S1` that never change, with numeric `id`s for `tickets.py`.
- Toml row order = build order; status only from `tickets.py`.
- Design as the first task of a story, approved before code.
- Coded decisions (U, K) recorded with dates.
- A mind map + kanban + design canvas monitor that updates by itself.
- A handover at the end of every session.
- The product owner is the only one who declares a story done.
