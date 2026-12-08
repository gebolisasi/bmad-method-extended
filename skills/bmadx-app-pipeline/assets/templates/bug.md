---
id: {m}
code: E{n}-B{k}
type: bug
title: "{symptom the user sees}"
parent: epic-{name}
phase: MVP
kind: code
design: ""
covers: [E{n}-REQ-{x}]
okrs: []
invariants: []
context: []
after: [{id of the original story}]
refined: true
hitl: true
risk: low
---

# {symptom the user sees}

## Description

{Symptom, steps to reproduce, cause, and the earlier decision (e.g. K7 of E1-S4) that triggered it. Who found it and when. The fix the user chose.}

## Requirements

- **E{n}-B{k} ({name}):** WHEN {condition}, the app shall {correct behaviour}.
- **E{n}-B{k} ({name}):** IF {edge condition}, THEN the app shall {behaviour}.

## Invariants & Boundaries

- Must not change: {correct behaviour that must stay}

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| | | | Regression test |

Verify: {user steps}
