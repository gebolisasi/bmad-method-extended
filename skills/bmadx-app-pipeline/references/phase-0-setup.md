# Phase 0: Setup

Goal: the repo is ready, the pinned BMad Method version is installed for the agents the user
works with, the initiative is active, and `bmadx.toml` is filled in.

## Steps

1. **Profile.** Copy `assets/bmadx.toml` to the repo root. Fill it in with the user. Ask for every
   empty REQUIRED value in a single message.
2. **Prerequisites.** Check `git --version`, `node --version` (22+), `uv --version`. If something
   is missing, give the install command for the user's OS and stop until it is installed.
3. **Git.** `git init` if needed, plus a `.gitignore` for the chosen stack (include `.env`,
   `node_modules`, build folders). The user creates the private remote, or the agent uses the git
   host's CLI if already signed in (ask first).
4. **Install BMad.** The target version is `bmad.version` (this skill was tested with 7.2.1,
   released 7 Dec 2026). Pick one:
   - Official installer, interactive: `npx bmad-method`, then choose modules and tools.
   - Official installer, unattended: `npx bmad-method install -m method -t claude-code,codex -y`
     (replace the `-t` list with the user's tools; see `references/agents-and-tools.md`).
   - Skills CLI, latest per module:
     `npx skills add bmad-code-org/BMAD-METHOD/skills/core-tools --skill '*'`, then
     `npx skills add bmad-code-org/BMAD-METHOD/skills/method --skill '*'`.
   - Skills CLI, pinned: `npx skills add bmad-code-org/BMAD-METHOD#v7.2.1 --skill '*'`.
   If the command format differs from the latest BMad documentation, follow the documentation.
5. **BMad setup.** Invoke the `bmad` skill and run setup (`/bmad setup` in Claude Code; in other
   agents name the skill). Setup writes `_bmad/`. Check with `npx bmad-method status`.
6. **Initiative.** Create the container `<output_folder>/initiative-<slug>/` with the file
   `initiative-<slug>.md` (frontmatter `type: initiative`, `title`, `parent: none`, `sources`).
   Set `core.active_initiative` through the `bmad` skill (stored in
   `_bmad/custom/config.user.toml`). Since v7.2.1 a sole initiative is picked automatically when
   the setting is empty, but set it explicitly anyway.
7. **Ship this skill with the repo.** Copy this skill folder into the project skill folder of every
   agent the team uses (see `references/agents-and-tools.md`), so other devices and teammates get
   the same version.
8. **Commit** `Setup: BMad v<version>, initiative <slug>` and write a handover.

## Checks

- `npx bmad-method status` reports the same version as `bmad.version`.
- `uv run _bmad/method/scripts/tickets.py status <output>/initiative-<slug>` runs without error.
- `bmadx.toml` has no empty REQUIRED values.

## Version notes

- v7.0.0 replaced `epics.md`, `sprint-status.yaml`, and `stories.yaml` with the ticket tree, and
  renamed `bmad-help` to `bmad`. Do not follow v6 guides.
- v7.2.0 added EARS requirements, `spec_lint.py`, and `tickets.py trace`.
- v7.2.1 uses `[core.knowledge_sources.<id>]` for project knowledge sources; the old
  `[[knowledge.sources]]` table is no longer supported. `_bmad/` updates now touch only
  setup-owned files, so they are safe while other sessions are running.
