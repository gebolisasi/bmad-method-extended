# Example: DriveQuiz (fictional)

DriveQuiz is a made-up example: a free PWA for driving-licence theory test practice. It shows the
shape of every artifact. Do not copy its content into another project.

## bmadx.toml (excerpt)

```toml
[project]
name = "DriveQuiz"
slug = "drivequiz"
description = "Free PWA for car and motorcycle driving-licence theory test practice"
primary_users = "first-time licence applicants aged 17 to 25"
domain = "drivequiz.example"
mvp_live_date = "2027-03-01"

[tech]
stack = "Next.js PWA, PostgreSQL, Docker Compose, Nginx"
login = "Google OAuth"
```

## PRD (summary)

- **OKRs**

  | ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | OKR-1 | New accounts by 1 Jun 2027 | 0 | 1,000 | 3,000 | 8,000 | `account_created` event · weekly | E1-S4 |
  | OKR-2 | Users who finish 1 mock exam | 0 | 30% | 45% | 60% | `exam_completed` event · weekly | E3-S1 |

- **Invariants**: INV-1 no paywall; INV-2 every page shows "DriveQuiz is not affiliated with any
  licensing authority"; INV-3 the only personal data stored is name and email.
- **Epic map**

  | Epic | Name | Phase | Outcome |
  | --- | --- | --- | --- |
  | E1 | Foundation & accounts | MVP | A new user reaches the first question within 60 seconds on the live app. |
  | E2 | Question bank & admin | MVP | A valid question CSV lands as drafts; only published questions are shown. |
  | E3 | Practice & mock exam | MVP | A user finishes a 30-question mock exam and sees a score per road-sign category. |
  | E4 | Question production | MVP | 600 published questions with explanations. |
  | E5 | Weakness analysis | 1.5 | The next practice set prioritises the lowest-scoring category. |

## E1 tickets.toml (excerpt)

```toml
[[entry]]
id = 1
code = "E1-S1"
type = "story"
title = "DriveQuiz design system"
phase = "MVP"
kind = "design"
description = "Colour, type, button, and question-card tokens exist as the reference for every screen."
verify = "The owner opens /design and finds every component with its contrast ratios."
covers = ["E1-REQ-01"]
after = []
hitl = true
risk = "low"

[[entry]]
id = 4
code = "E1-S4"
type = "story"
title = "A user signs up with Google and reaches the first question"
phase = "MVP"
kind = "code"
description = "One-tap Google sign-in, a two-question onboarding, then one sample question."
verify = "A new Google account on a phone reaches the sample question within 60 seconds; events are recorded."
covers = ["E1-REQ-07", "E1-REQ-08", "E1-REQ-09"]
invariants = ["INV-1", "INV-3"]
after = [1, 3]
hitl = true
risk = "high"
```

## Story E1-S4 (excerpt)

```markdown
## Requirements

- **E1-REQ-07 (Google sign-in):** The sign-in screen shall show "Continue with Google" as the only sign-in method.
- **E1-REQ-08 (Onboarding):** WHEN a new account is created, the app shall ask for the licence type (car or motorcycle).
- **E1-REQ-09 (Event):** WHEN a new account is created, the server shall record an `account_created` event.
- **E1-REQ-09 (Denied):** IF Google denies consent, THEN the app shall return to the sign-in screen with a message and a retry button.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E1-REQ-07 | Open the sign-in screen | Only the Google button | UI test |
| E1-REQ-08 | New account | Licence-type question, then the sample question | UI test |
| E1-REQ-09 | New account created | One `account_created` row | Database query |
| INV-3 | After sign-up | The users table holds only name and email | Database query |

Verify: the owner uses a new Google account on a phone over mobile data and reaches the sample question within 60 seconds.
```

## Plan E1-S4: owner decisions (excerpt)

```markdown
**Owner decisions (2027-01-10):**
- K1 Sign-in library: OAuth flow written with fetch + PKCE, no auth library that stores tokens (INV-3). Approved.
- K2 Session: random token in an httpOnly cookie; the database stores only its hash. Valid for 60 days. Approved (first proposal was 90 days).
- K3 Sample question: the "no parking" sign, 4 options, answer C. Approved.
```

## Bug E1-B1 (excerpt)

```markdown
# Signed-in users still see the sign-in screen

Cause: decision K7 of E1-S4 made the home page static so it opens offline, so the home page never reads the session.

- **E1-B1 (Skip sign-in):** WHEN a user with an active session opens `/`, the app shall send them to `/practice` without a tap.
- **E1-B1 (Offline):** IF the network is unavailable, THEN `/` shall still show the sign-in screen from cache without errors.
```

## Handover (excerpt)

```markdown
# Handover: E1 broken down, next E2
Date: 2027-01-05
## Status
- 5 E1 stories approved (E1-S1 to E1-S5). Commit "Tickets E1 Foundation & accounts: 5 stories approved".
## Decisions that must be followed
- S2: the old-domain redirect is folded into E1-S3 because it is a single Nginx line.
## Next steps
- Phase 3 for E2. Read only the E2 PRD section and its "Kept for this epic".
```

## The same shape for other apps

| App | Foundation epic | U4 core components | Content story | Typical HITL steps |
| --- | --- | --- | --- | --- |
| Clinic queue | patient accounts + walking skeleton | schedule card, queue ticket | clinics and doctors list | messaging business account, domain |
| Small-shop point of sale | shop accounts + offline PWA | transaction row, receipt | initial product catalogue | receipt printer, payment gateway sandbox |
| Course catalogue | accounts + walking skeleton | course card, video player | first 20 courses | video storage, transactional email |
