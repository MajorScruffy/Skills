---
name: ui-motion
description: >
  Motion for an interface. Use when adding, changing, or reviewing an
  animation, transition, hover, or press, or when deciding whether
  something should move.
---

# UI motion

## 1. Gate

Place the action on a tier:

- **Constant.** Keyboard shortcuts, command palettes, and anything used many times a day. The state changes instantly.
- **Often.** Hover and moving through a list. A fast, small change, or none.
- **Sometimes.** A modal, a drawer, a toast, a menu. A normal transition.
- **Rare.** A first-run moment, a success, or a marketing beat. The only tier where a longer, expressive move belongs.

Name one purpose: feedback, origin, state, continuity, explanation, or delight. Explanation belongs to marketing and onboarding. Delight belongs to the rare tier. An unnamed purpose stays still.

Done when you have a tier and a purpose, or you have left the element still.

## 2. Build

Skip this step when the gate left the element still.

Use the codebase's curve and duration tokens when they exist. Define a missing curve next to the rule that uses it.

Pick the cheapest tool that can do the job:

- A CSS transition for hover, press, color, and a state you toggle with a class.
- A CSS animation for a predetermined move that must stay smooth while the page loads.
- The Web Animations API when script must start a move and the move is not a spring.
- A motion library for a spring or a drag.

Animate `transform` and `opacity`. A transition lists each property by name. An accordion may animate height. A crossfade may use a blur under 20px.

Entrances and exits use ease-out, `cubic-bezier(0.23, 1, 0.32, 1)`. Ease-in holds back the moment someone is watching. A move that stays on screen uses `cubic-bezier(0.77, 0, 0.175, 1)`. Hover and color use `ease`. A drawer or sheet uses `cubic-bezier(0.32, 0.72, 0, 1)`. A loop or a progress bar uses `linear`.

Durations: a press 100–160ms, a tooltip or popover 125–200ms, a menu 150–250ms, a modal or drawer 200–500ms. Any other interface motion stays under 300ms unless the tier is rare. The exit takes the entrance's path and a slightly shorter time.

An entrance starts near full size, around `scale(0.95)`, with opacity. A popover, menu, or tooltip sets its transform origin on the trigger. A modal stays centered. A press settles at about `scale(0.97)`.

Hover motion applies only under `@media (hover: hover) and (pointer: fine)`.

Reduced motion keeps a short fade or color change when that change carries state, and drops travel and loops.

One moment per view carries the motion. The other sections are already in place. A group that is that moment staggers by 30–80ms.

A control the person can fire twice in a second uses a transition, so a second trigger continues from the current value. A drag uses a spring with bounce between 0.1 and 0.3. A layer that closes but stays mounted sets `visibility: hidden` at the end of the exit, so it leaves the tab order.

Done when the change names its tool, properties, curve, and duration, and the reduced-motion rule ships with it.

## 3. Report

When the gate left the element still, the result is the tier and the purpose. Write no motion.

When the user asked for a review, leave the code unchanged. Return one table with the columns Before, After, and Why, one row per issue.

When you changed the motion, the code is the result. Add three lines at most: the tier and the purpose, the tool and the timing, and anything that has to be judged by watching it.

Done when a still element is reported in those words, a review is only the table, or a change is in the code with those lines.
