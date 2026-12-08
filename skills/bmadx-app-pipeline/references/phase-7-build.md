# Phase 7: Build per story

One session per story or bug. The build engine is the `bmad-build` skill (interactive) or
`bmad-build-auto` (no interaction, for `hitl = false` stories). This skill adds the design gate,
K decisions, and HITL.

## Picking a story

`tickets.py next <tickets-folder>` or `#1` on the monitor. Never pick a story whose prerequisites
are not done or in review.

## Flow

1. **Plan.** `bmad-build` writes `story-<title>-plan.md`. Make sure the Intent section holds
   Traces (REQ, INV, OKR), Problem, Approach, and an **Owner decisions** list coded K1, K2, ...
   Send each K with a recommendation; the user chooses. After approval the Intent is frozen
   (`<frozen-after-approval>`) and changes only if the user renegotiates.
2. **Design** (when the story has new screens). Mockup per Phase 5, shown on `/design`, approved
   before code.
3. **Code and tests.** Unit and integration tests for every Verification row that can be
   automated. Run the full test suite and build. Secrets live only in the server's `.env`.
4. **Review.** `bmad-code-review` for medium or high risk; for low risk the quick review built into
   `bmad-build` is enough.
5. **Browser check** when the UI changed: open the local app, repeat the Verify steps, send a
   screenshot.
6. **Commit** `feat(E1-S3): ...` and push according to `work.deploy`. Make sure CI is green and the
   production smoke test passes.
7. **Runbook.** This story's human steps go into `runbook_dir` (Phase 6).
8. **Status.** `bmad-build` stops at `built` (shown as review). Ask the user to run the `Verify:`
   line in production.
9. **Done.** When the user says it passed, mark it done (`tickets.py mark` or through Sofia) and
   commit `Story E1-S3: done and approved` with a summary of what was tested. If it fails: file a
   bug, or go back to step 3, depending on whether the behaviour is written in a requirement.

## Unattended mode

For stories with `hitl = false` and `risk = "low"`, the user may ask for several stories to be
built in a row with `bmad-build-auto` (or the BMad Loop orchestrator). Stories still stop at
`built`; the user reviews them together in the monitor's review column.

## Checks before asking for HITL

- Every automated Verification case passes.
- No `TODO` without a story code.
- The footer or disclaimer required by the invariants still shows.
- The monitor shows the story in the review column.
