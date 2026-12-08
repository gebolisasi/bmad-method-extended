# Phase 5: Design

Designs are **HTML mockups** in the repo, not files in a paid or quota-limited design tool.
Reasons: every agent can produce them, they are versioned in git, they show on the `/design`
canvas, and their tokens are exactly the app's tokens. Other design tools (Figma, Paper, Stitch)
remain allowed; export their output as PNG to `design.external_images_dir/<CODE>/` so it shows on
the canvas too.

## Design-system story (usually E1-S1)

Coded decisions U1, U2, ..., each approved by the user:

| Code | Minimum content |
| --- | --- |
| U1 Palette | primary, primary pressed, primary light, background, surface, border, control border, text, secondary text, disabled, success, error, warning. Every text pair passes WCAG AA (4.5:1; 3:1 for component borders). Offer 2 to 3 colour directions. |
| U2 Typography | one openly licensed font family, a rem scale (large title, screen title, section title, card title, body, small, small label), line heights, the weights in use. |
| U3 Buttons | primary, secondary, text, disabled; at least 48 px tall for touch; visible focus state. |
| U4 Core components | the 1 to 3 components shown most often in this app (e.g. question card, product card, transaction row) with all their states. |
| U5 Signature components | components that set the product apart (e.g. a support card, a promo banner), if any. |

Output:

- `design/tokens.css` (path from `design.tokens`): CSS variables for every token. The single
  source; the app and every mockup import it, so mockup and app tokens never drift apart.
- `story-design-system-mockup.html`: the component page.

## Mockups per story

- File name `<story-file-name>-mockup.html` next to the story file; set the story's `design` field
  to that file name.
- Start from `assets/templates/mockup.html`. Structure rules (read by the canvas):
  - one `<section>` per screen;
  - inside it `.artboard-label` (screen name), `.artboard` (width `design.artboard_width`), and
    an optional `<ul class="design-notes">` for notes and decision codes;
  - import tokens with `<link rel="stylesheet" href="<relative path to design/tokens.css>">`. The
    canvas inlines that file automatically.
- Show every important state: empty, loading, error, success, disabled, long data.
- UI copy is real copy from the PRD, not lorem ipsum.
- The user approves the mockup **before** the screen's code is written. Revisions after code
  exists are recorded as K decisions in the plan.

## Checks

- Open `/design` on the monitor; the mockup renders without errors.
- Check the contrast of the colour pairs in use (any tool; report the ratios).
- No font sizes in px outside the U2 scale.
