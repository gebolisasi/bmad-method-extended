# Agents and tools

This skill follows the open Agent Skills format (`SKILL.md` + `references/` + `assets/` +
`scripts/`). Its content uses no tool specific to one agent. This page maps what differs between
agents. Paths were checked in December 2026; if an agent's documentation says otherwise, follow
the documentation.

## Skill folder locations

| Agent | Project | User (global) |
| --- | --- | --- |
| Claude Code | `.claude/skills/<skill>/` | `~/.claude/skills/<skill>/` |
| Codex | `.agents/skills/<skill>/` | `~/.agents/skills/<skill>/` |
| Antigravity (App, IDE, CLI) | `.agents/skills/<skill>/` (legacy: `.agent/skills/`) | `~/.gemini/config/skills/<skill>/` |
| Cursor | `.cursor/skills/` or `.agents/skills/` (also reads `.claude/skills/`) | `~/.cursor/skills/` |
| Gemini CLI (replaced by Antigravity CLI on 18 Jun 2026) | `.gemini/skills/` or `.agents/skills/` | `~/.gemini/skills/` |
| Others (Windsurf, Amp, Auggie, ...) | usually `.agents/skills/` | see the agent's docs |

In practice: keep one copy in `.agents/skills/` (Codex, Antigravity, Cursor, Gemini CLI) and one in
`.claude/skills/` (Claude Code). The `install.py` script at the root of this skill's repo does that.

Note: the BMad v7.2.1 docs list `.agent/skills/` for Antigravity, while the Antigravity docs use
`.agents/skills/` and read `.agent/skills/` only for backward compatibility. For BMad's own skills,
keep what the BMad installer creates; for this skill use `.agents/skills/`.

## Invoking a skill

| Agent | How |
| --- | --- |
| Claude Code | `/bmadx-app-pipeline`, or describe the task and the skill loads from its description |
| Codex | mention `$bmadx-app-pipeline` or pick it from the skill list |
| Antigravity, Cursor, others | name the skill or describe the task; the agent loads it from its description |

BMad skills are invoked the same way (`bmad`, `bmad-agent-pm`, `bmad-build`, ...).

## Tool equivalents

| Need | When the agent has | When it does not |
| --- | --- | --- |
| Viewing the monitor and the app | a browser tool (built-in browser, browser extension, browser agent) | ask the user to open the URL and send a screenshot |
| Preview server | the agent's preview config (e.g. `.claude/launch.json`) | run the command in a background terminal |
| Parallel work | subagents or parallel sessions | work sequentially |
| External PRD document | a document connector | use `prd_location = "repo"` |
| A task list the user can see | the agent's plan or todo tool | list the steps at the top of the reply |
| Memory across sessions | the agent's memory | handover files (always written, whatever the agent) |

## Size limits

Some agents truncate what they load from a skill (Antigravity, for example: about 24,000 bytes of
preloaded body). `SKILL.md` is deliberately short; details live in `references/` and are read only
when that phase is in progress.
