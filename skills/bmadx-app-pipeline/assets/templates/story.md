---
id: {m}
code: E{n}-S{m}
type: story
title: "{story title}"
parent: epic-{name}
phase: MVP
kind: code             # code / design / content / ops
design: ""             # story-{title}-mockup.html when the story has screens
covers: [E{n}-REQ-01]
okrs: []
invariants: []
context: []
after: []
refined: true
hitl: true
risk: medium           # low / medium / high
---

# {story title}

## Description

{The value for the user in 2 to 3 sentences. With new screens: "The first task of this story is the mockup of ...". If there are human steps, mention them briefly.}

## Requirements

- **E{n}-REQ-01 ({name}):** The {system} shall {behaviour}.
- **E{n}-REQ-02 ({name}):** WHEN {trigger}, the {system} shall {response}.
- **E{n}-REQ-03 ({name}):** IF {unwanted condition}, THEN the {system} shall {response}.

## Invariants & Boundaries

- Binding invariants: `INV-{n}` ({name})
- Must not change: {behaviour or files from other stories that must stay as they are}
- Out of scope: {what belongs to other stories}

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E{n}-REQ-01 | | | Automated UI / integration / query / manual |

Verify: {one sentence the user runs personally in production}

## References

- parent: {epic path}, Requirements
- prd: {PRD path or link}, {section}

## Notes

- Human steps: {console, server, DNS, secrets} → runbook `docs/runbook/E{n}-S{m}-{topic}.md`
- Decision (YYYY-MM-DD): ...
