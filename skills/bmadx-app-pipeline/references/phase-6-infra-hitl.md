# Phase 6: Infrastructure and HITL runbooks

Goal: an empty app (walking skeleton) is live on the production domain from the start, and every
step that needs a human is written as a runbook the user can follow.

## Walking skeleton (foundation story, usually E1-S3)

- An app skeleton with a home page, base layout, any footer or disclaimer required by the
  invariants, a health check, and one test.
- A container or deploy bundle matching `tech.hosting`, numbered database migrations that run
  automatically on start, and a `.env.example` holding variable names only.
- CI: test → build → deploy (`work.deploy`). For a VPS: the deploy SSH key is restricted to one
  script (forced command) that only accepts the SHA of a commit that passed the tests.
- When `work.staging = false`, these are required: a smoke test after deploy (health check) and a
  rollback script to the previous image or commit.
- Daily database backups **and a restore test** at least once before the MVP goes live.

## HITL runbooks

The agent never runs steps on servers, identity or captcha or payment or email consoles, DNS, or
secrets. It writes them in `docs.runbook_dir`:

```
docs/runbook/
  README.md                  # index + status of each runbook (pending / done, date)
  01-server-base.md          # one-off general server steps
  E1-S3-walking-skeleton.md  # one file per story that has human steps
  E1-S5-login.md
```

File format (template `assets/templates/runbook.md`): goal, prerequisites, numbered steps with
exact commands, the expected result of each step, "Done check", and how to roll back.

When to write:

- General server steps are written while the walking skeleton is built, not after every story
  exists.
- Story-specific steps are written when that story enters Phase 7, before it reaches review.
- Steps that depend on code that does not exist yet are marked `TODO(E?-S?)`.

If the user runs a runbook with help from another assistant (a chat on a phone, an agent on the
server), also write a short brief in `docs.handover_dir`: context, the runbook to follow, which
values may be shared, and what must not be done (for example pasting secrets into a chat).

## Checks

- The production domain serves the walking skeleton over HTTPS.
- Deploy from push to live runs without manual steps.
- The smoke test and the rollback were each tried once.
- The runbook README records which runbooks have been run.
