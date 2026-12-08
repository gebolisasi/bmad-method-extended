# Phase 1: PRD

Goal: a PRD sharp enough to break into tickets without guessing. Written with John (skill
`bmad-agent-pm`) using BMad's initiative-level `prd` template.

## Location

- `docs.prd_location = "repo"` (default): `<output>/initiative-<slug>/prd.md`. Portable to every
  agent and versioned in git.
- `"external"`: the PRD lives in a document service (Claude Docs, Google Docs, Notion). The repo
  keeps a `prd.md` holding only the link, and the PRD is registered as a BMad knowledge source
  (`[core.knowledge_sources.<id>]`, v7.2.1 format; ask the `bmad-customize` skill to write it).
  Agents without access to that service cannot read the PRD: tell the user about this risk.

## Content (the 9 sections of the `prd` template)

1. **Problem and users.** Who, their pain, the evidence.
2. **OKRs.** A table. Every OKR has a measurement the app itself can produce (usually an `events`
   table), a baseline, and three thresholds.
3. **Scope and non-goals.**
4. **Invariants** `INV-1..n`: rules no story may break (privacy, cost, disclaimers, technical
   limits). One "must" or "must not" sentence each.
5. **Shared nouns and seams.** Domain terms, core data model, boundaries between modules.
6. **Journeys** `UJ-1..n`.
7. **Capabilities Matrix** `CAP-1..n`, each pointing to journeys and OKRs.
8. **Epic map** `E1..En`. Each epic: name, phase (MVP / 1.5 / 2), a one-sentence testable outcome,
   the CAPs and OKRs it covers, dependencies, and a **"Kept for this epic"** subsection holding
   feature details, data formats, UI copy, and decisions that only matter when the epic is broken
   down.
9. **Open decisions and risks** `OQ-1..n`, each with a recommendation.

## Rules

- The MVP live date never slips: if the scope does not fit, propose cutting features or moving an
  epic to phase 1.5.
- The first epic is always the foundation: accounts or access, the design system, and a live
  walking skeleton.
- Every OQ must be decided before Phase 2. An OQ deliberately postponed gets a date and an owning
  epic.
- Proposals are sent according to `work.approvals`.

## Checks

- Every CAP is covered by at least one epic; every OKR is owned by at least one epic.
- Every epic has an outcome the user can test personally.
- No `[PROPOSAL]` markers remain.
- `initiative-<slug>.md` has a Notes section with this phase's structural decisions.

Commit: `PRD: ...` (when in the repo), then a handover.
