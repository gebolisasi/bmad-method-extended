# bmad-method-extended

A cross-agent skill for building a new app on **BMad Method v7.2.x** (tested with v7.2.1,
released 7 Dec 2026): PRD, epic and story ticket tree, live monitor, designs as HTML mockups, HITL
runbooks, then per-story builds through deploy.

Format: [Agent Skills](https://agentskills.io/specification) (`SKILL.md` + `references/` +
`assets/` + `scripts/`), so it works in Claude Code, Codex, Antigravity, Cursor, Gemini CLI, and
any other agent that supports the standard.

## Contents

```
skills/bmadx-app-pipeline/
  LICENSE.txt                  # Apache-2.0, travels with the skill
  SKILL.md                     # entry point: phase order, approval gates, checks
  references/
    working-rules.md           # language, approvals, ticket IDs, git, saving context
    phase-0-setup.md           # repo, install BMad, initiative, bmadx.toml
    phase-1-prd.md             # 9-section PRD from BMad's `prd` template
    phase-2-3-tickets.md       # epic and story layers (EARS, Verification, bugs)
    phase-4-monitor.md         # mind map + kanban + design canvas monitor
    phase-5-design.md          # design system U1..U5, HTML mockup per story
    phase-6-infra-hitl.md      # walking skeleton, deploy, runbooks in the repo
    phase-7-build.md           # bmad-build, K decisions, HITL, done
    agents-and-tools.md        # skill folders and tool equivalents per agent
    critique-and-decisions.md  # critique of the original scheme and its fixes (C1..C14)
    example-drivequiz.md       # a complete fictional example
  assets/
    bmadx.toml                 # project profile
    templates/                 # epic, story, bug, handover, runbook, mockup.html, tokens.css
  scripts/monitor/             # serve_monitor.py, build_monitor.py, designs.py + 2 HTML pages
install.py                     # copies the skill into agent skill folders
LICENSE, NOTICE                # Apache-2.0
```

## Install

Prerequisites: git, Node.js 22+, [uv](https://docs.astral.sh/uv/).

```bash
# into a project repo: .claude/skills (Claude Code) and .agents/skills (Codex, Antigravity, Cursor)
uv run --no-project python -I install.py --project /path/to/project-repo

# only some agents, or into user folders
uv run --no-project python -I install.py --project /path/to/repo --agents claude,codex
uv run --no-project python -I install.py --global --agents claude,antigravity
```

Or copy `skills/bmadx-app-pipeline/` by hand into an agent's skill folder (table in
`references/agents-and-tools.md`).

Then, in the project repo, ask the agent: "start a new app project with bmadx-app-pipeline". The
skill copies `bmadx.toml`, asks for the required values, and installs BMad (Phase 0).

## The flow in short

| Phase | Output |
| --- | --- |
| 0 Setup | BMad v7.2.x installed, active initiative, `bmadx.toml` |
| 1 PRD | 9 sections, every open question decided |
| 2 Epics | `tickets.toml` + epic files, order = dependencies |
| 3 Stories | full MVP stories (EARS), later-phase epics as placeholders |
| 4 Monitor | `http://127.0.0.1:8765` mind map, kanban, `/design` |
| 5 Design | `design/tokens.css` + a mockup per story, approved before code |
| 6 Infra | walking skeleton live, automatic deploy, runbooks in `docs/runbook/` |
| 7 Build | per story: plan + K decisions → mockup → code + tests → HITL → done |

## How it relates to similar tools

| Tool | Strength | What this skill takes from it |
| --- | --- | --- |
| BMad Method v7 | role agents, ticket tree, `tickets.py`, `bmad-build` | used directly as the engine |
| GitHub Spec Kit | specification at the centre, works across agents | the spec (PRD + EARS) lives in the repo, not in chat |
| Spec Kitty / Spec Mix | kanban board and work-status dashboard | a local mind map + kanban monitor driven by `tickets.py` |
| cc-sdd (Kiro style) | requirements → design → tasks as skills | design as a required step before code |

This skill does not replace BMad. It adds ID conventions, an approval rhythm, a monitor, a mockup
workflow, and HITL runbooks that stock BMad does not have.

Documents default to English; set `work.language` in `bmadx.toml` (for example `"id"`) to have the
agent reply and write project documents in another language.

## License

[Apache License 2.0](LICENSE): free to use, modify, and redistribute, including commercially, as
long as the license and the [NOTICE](NOTICE) file are kept and changed files are marked. A copy of
the license also ships inside the skill folder (`LICENSE.txt`), so it travels with every install.

BMad Method is a separate project under its own license; it is not bundled here.
