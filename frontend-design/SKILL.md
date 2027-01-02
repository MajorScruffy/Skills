---
name: frontend-design
description: >
  Visual design for a page, screen, or component. Use when building new
  UI, replacing an existing look, or polishing type, color, spacing, or
  hierarchy.
---

# Frontend design

## 1. Read the surface

Read the project for color, type, spacing, and any design notes. Use those values. Add a token only when the surface needs a role the project does not have.

Name the subject, who it is for, and the one job of this surface. Pick the mode from the surface:

- **Persuade.** The visitor decides (landing, pricing, marketing). One bold choice, taken from the subject's materials.
- **Operate.** The visitor does a task (app, dashboard, tool). Familiar patterns, tight hierarchy, the real work in the opening view.
- **Read.** The visitor understands (docs, article). Measure, contrast, and order do the work.
- **Experience.** The visitor is inside the work (portfolio, gallery). The work leads and the chrome recedes.

A new surface, or a request to replace the look, gets a new direction. The current look is evidence of what to leave. A polish or a fix keeps the current identity, copy, and behavior, and changes only the part named.

Use facts the user or the repo supplied. Where a number, a quote, a logo, or a customer name is missing, leave that slot empty and ask for that fact. Infer audience, tone, and job, and say the inference in one line.

Done when you can name the subject, the audience, the job, the mode, and whether this pass keeps or replaces the look.

## 2. Plan

Skip this step on a polish or a fix.

State the plan in the reply, then build in the same turn.

- **Color.** Four to six named roles.
- **Type.** One family, or two that differ in form. Name the role of each.
- **Opening view.** What is visible in the default state, in one sentence: the characteristic thing in the subject's world, the job, and the primary action.
- **Signature.** The one element someone would remember. The rest stays quiet.

Compare the plan to a neighboring product in the same category. Revise any axis that product would share unchanged, and say what changed.

Revise an axis that landed on an unchosen default, unless the user asked for that look: warm paper with a high-contrast serif and a clay accent; near-black with a single acid accent; a field of identical rounded cards under the same soft shadow; a big number as the hero; a gradient from purple into blue; one italic or recolored word in the headline; a small-caps label over every heading.

Done when the revised plan names color roles, type roles, the opening view, and the signature, and the signature belongs to this subject.

## 3. Build

Declare color and type once. The rest of the CSS refers to those names.

On a new surface or a replaced look, the opening view holds the signature, the job, and one primary action. Each section below it carries one idea.

A control's label says what happens, and that action keeps the same words through the flow. An empty state and an error say what to do next, in the interface's voice.

Icons come from one set, at one stroke weight.

The resting state is visible without script. Body text meets 4.5:1 contrast. A touch target is at least 44px. Focus is visible. The layout holds at a phone width.

When something moves, follow `ui-motion`.

Done when the code matches the plan, or the current look on a polish, and the rules in this step are in the code.

## 4. Look once

Open the rendered surface at a desktop width and at a phone width. Fix overflow, clipped text, a missing face, and a control that does not work. Then fix the two weakest points against the plan, or against the current look on a polish. Look again only when a fix is still broken. If you cannot render it, say so.

Done when both widths match that target, or you have said that you could not render the surface.

## Deliver

Leave the files in place. In a few lines, name the mode, the signature, and whether you kept or replaced the look. Name any fact or asset still missing.
