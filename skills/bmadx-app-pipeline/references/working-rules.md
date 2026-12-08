# Working rules (apply to every phase)

Read `bmadx.toml` first. Its values override the defaults in this file.

## Language and style

- Reply and write documents in `work.language`. Technical terms (file names, commands, BMad
  statuses) stay as they are.
- When `reduce_em_dashes = true`: avoid the em dash (—). Use a colon or a comma.
- OKRs are always a table: ID, Measure, Baseline, Passable, Good, Excellent, How Measured,
  Owning Stories.
- Never copy PRD content into other files. Refer to it by section and ID.

## Proposals and approvals

- Every proposal the agent puts into a document is marked `[PROPOSAL <code>]`, e.g.
  `[PROPOSAL U3]`.
- Code prefixes: `U` design system, `K` technical decision in a story plan, `S` structure or
  breakdown, `O` OKR, `Q` answer to an open question.
- `approvals = "per-item"`: send one proposal per message and wait for the answer.
- `approvals = "by-risk"`: group low-risk proposals into one numbered list the user can approve at
  once ("approve all except K4"); medium and high-risk proposals still go one at a time. High risk
  means touching personal data, security, cost, or anything hard to undo.
- Every proposal states the recommendation and its reason in one sentence, plus alternatives.
- Remove the `[PROPOSAL]` marker only after approval. Record the decision as
  `Decision (YYYY-MM-DD): ...` in the Notes section of the file concerned.

## Sources of truth

| Topic | Source |
| --- | --- |
| Problem, OKRs, invariants, capabilities, epic map | the PRD (`docs.prd_location`) |
| Ticket status | `tickets.py status` / `next`. Never written by hand in story frontmatter. |
| A story's technical decisions | the Intent block and "Owner decisions" in `*-plan.md` |
| Screen design | the approved `*-mockup.html` |
| Human steps on servers and consoles | `docs.runbook_dir` |
| Context between sessions | the newest handover file |

## Ticket IDs

- Epic `E1`, story `E1-S1`, bug `E1-B1`, spike `E1-X1`. Not BMad's `E01` format.
- `id` in `tickets.toml` and frontmatter stays a number so `tickets.py` works: epic id 1 = E1,
  story id 3 in epic 1 = E1-S3. The `code` field holds the text `E1-S3` for humans and the monitor.
- Numbers are never changed or reused. A cancelled story is marked dropped, not deleted. Moving a
  story to another epic uses `tickets.py move`, which handles ids and `after`.
- Row order in `tickets.toml` = build order (following dependencies), not number order.

## Extra fields (see `[extensions]` in `bmadx.toml`)

| Field | Values | Used by |
| --- | --- | --- |
| `code` | `E1-S3` | monitor, commits, conversation |
| `phase` | `MVP` / `1.5` / `2` | monitor tags, priority |
| `kind` | `code` / `design` / `content` / `ops` | monitor, choice of build flow |
| `design` | mockup HTML path relative to the story, or a design-tool link | `/design` canvas |

BMad's own fields must be used correctly: `after` (dependencies), `hitl` (true when a human must
act), `risk`, `covers` (requirements satisfied), `okrs`, `invariants`, `refine`.

The monitor also reads the older field names `kode`, `fase`, `jenis`, and `desain`, so existing
trees keep working.

## Git

- Commit only at the end of an approved step, or when the user asks.
- Message patterns:
  - `Setup: BMad v<version>, initiative <slug>`
  - `PRD: <summary>` (when the PRD is in the repo)
  - `Tickets: epic layer E1 to En`
  - `Tickets E<n> <epic name>: <count> stories approved`
  - `Handover: <from> to <to>`
  - `feat(E1-S3): ...`, `fix(E1-B1): ...`, `docs(E1-S3): ...`, `chore(E1-S3): ...`
  - `Story E1-S3: done and approved`, with a body saying what the user tested during HITL.
- Never ask the user to type a token or password in the terminal. Use the credential helper
  already on the user's machine; if a push fails on credentials, stop and explain.
- Never commit `.env`, keys, or database dumps.

## Saving context

- Do not read a long PRD in full. Read its outline or table of contents, then only the section of
  the epic at hand.
- Do not read every story. Use `tickets.py find <code>` and `tickets.py body <ref>`.
- End every session with a handover (`assets/templates/handover.md`): status, decisions that must
  be followed, next steps, files the next session must read.
