# Phases 2 and 3: Epics and stories

Done with Sofia (skill `bmad-agent-po`). This skill only adds conventions; the basic ticket shape
follows the ticket template shipped with the BMad `bmad-agent-po` skill (`tickets-template.toml`
in that skill's assets folder, not in this skill) and `tickets.py --help`.

## Layout (BMad v7.x)

```
<output>/initiative-<slug>/
  initiative-<slug>.md
  prd.md
  tickets/
    tickets.toml                       # one [[epic]] per epic, order = build order
    epic-<name>/
      epic-<name>.md
      tickets/
        tickets.toml                   # one [[entry]] per story/bug/spike
        story-<title>.md
        story-<title>-plan.md          # written by bmad-build
        story-<title>-mockup.html      # written in Phase 5/7
        bug-<title>.md
```

## Phase 2: epic layer

For each epic in the Epic map:

- An `[[epic]]` row in `tickets/tickets.toml`: `id`, `code`, `slug` (`epic-<name>`), `title`,
  `phase`, `description` (one-sentence outcome), `covers` (CAPs), `okrs`,
  `after = [{ epic = N, needs = "..." }]`.
- A file `epic-<name>/epic-<name>.md` from `assets/templates/epic.md`.
- Row order follows dependencies. Record the reason for every deviation from number order as a
  Decision in `initiative-<slug>.md`.

Commit `Tickets: epic layer E1 to En`, then a handover.

## Phase 3: stories

One session per one or two epics. Policy `work.breakdown`:

- `mvp-full` (default): MVP epics get full stories. Later-phase epics get one placeholder entry
  with `refine = true` titled "Break down epic <name>", so they still show on the monitor without
  writing stories that go stale before the MVP produces data.
- `all-upfront`: every epic gets full stories. Use when the user needs the whole map for planning
  or funding; warn that later-phase stories will need refining again.

For each story:

- An `[[entry]]` row in `epic-<name>/tickets/tickets.toml`: `id`, `code`, `type`, `title`,
  `phase`, `kind`, `description`, `verify`, `covers`, `invariants`, `after`, `hitl`, `risk`,
  `refine`.
- A file `story-<title>.md` from `assets/templates/story.md`.
- Requirements use EARS (required since v7.2.0), one behaviour per line:
  "WHEN <trigger>, the <system> shall <response>.", "IF <unwanted condition>, THEN the <system>
  shall ...", "WHILE <state>, ...", or a plain "shall" sentence for ubiquitous behaviour.
- The Verification section holds a table of cases and ends with one `Verify:` line the user can
  run personally without reading code.

Breakdown rules:

- A story is a vertical slice the user can test. Not "create the table" or "build the API".
- Setup stories that really stand alone: design system, repo and monitor, live walking skeleton,
  domain redirect. Everything else is folded into the first flow story that needs it.
- Screen design is not a separate story: it is the first task of the story that owns the screen.
- Human steps are marked `hitl = true` and detailed in Notes ("Human steps: ...").
- Content stories (data, questions, articles) use `kind = "content"` and have quality criteria a
  script can check where possible.
- Size: if Verification has more than about 10 cases, split the story.

Session flow:

1. Read the epic's PRD section (including "Kept for this epic").
2. Send the story list (code, title, kind, after, hitl, risk, one-sentence outcome) for approval.
   Do not write files yet.
3. After approval, write the toml rows and story files.
4. Run the ticket tree checks (SKILL.md) and `spec_lint.py` on the new stories.
5. Commit `Tickets E<n> <epic name>: <count> stories approved`, then a handover.

## Bugs

A bug the user finds becomes `bug-<title>.md` with code `E<n>-B<m>` in the epic that owns the
behaviour (`assets/templates/bug.md`). The Description names the cause and the earlier decision
that triggered it. Register it with `tickets.py add` or a new `[[entry]]` row with
`type = "bug"`. Bugs follow the Phase 7 flow.

## Changes after tickets exist

When the PRD changes: ask Sofia to replan (what changed, what is affected). Done stories are not
edited; create a new story or bug instead.
