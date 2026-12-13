---
name: design-page
description: >
  Build a self-contained HTML page for the high-level design of a feature:
  flow diagram first, then a short description of how the architecture works.
  Use when the user asks for a design page, a feature flow, a schema diagram,
  or an HTML explanation of how a feature fits together. After the user accepts
  a page of a new diagram type, save that type's rules into the skill. /design-page
---

# Design page

Build one HTML file an engineer can scan to see a feature's design and notice what is wrong with it. The flow diagram is the first thing on the page.

## 1. Read the design

Read the code or the notes the user named. List the stages a reader has to see, and what moves from one stage to the next.

Read each file in `references/`. Follow every file whose opening paragraph applies to this feature, and make the list that file asks for.

Done when the flow has a start, an end, and a name for what each arrow carries.

## 2. Write the page

Save one self-contained HTML file. Use `designs/<feature>.html` when the user names no path. No build step. The page holds no personal or production data. Light and dark follow `prefers-color-scheme`. Use the product's type and colors when the repo already defines them.

The page runs top to bottom:

1. **Flow.** Boxes are the stages or components. An arrow is the path between them, labeled with what moves or what happens. Show a branch only where the feature branches. Draw the lines after the boxes so each arrow stays visible.

2. **Architecture.** Write this as documentation: one explanation of how the feature works, in clear, natural English (avoid code identifiers, not normal domain terms), 400 words or fewer. Shorter is better. Follow the work from where it starts to where it ends. The next sentence follows from the one before it, and the next paragraph follows from the one before it. Write in active voice: name the part that acts and what it does next. When two copies of the same records exist, say which one wins. Name a rule only for the fields it uses. Leave out rates, box numbers, and other policy figures. A paragraph has no label.

3. **Type detail.** Add what the matching reference file specifies, in the order that file gives. Skip this section when no reference applies.

Each diagram fits in one desktop view. On a narrow window it scrolls sideways and the rest of the page stays in the column.

Done when the file stands alone and the flow sits above the architecture text.

## 3. Check it

Serve the file over HTTP and open it in a browser. At desktop width, and in dark mode, each arrow is visible and no label covers a line, a box, or another label. Read the architecture against the code. Keep a sentence only when the code does that, and name a rule only for the fields it uses. Count the words. More than 400 is too long, and a shorter explanation is better. If a paragraph does not follow from the one before it, rewrite the section as one explanation. Apply any extra check from a reference you used. Then open the file for the user.

Done when the picture matches the list from step 1, the architecture is one explanation of 400 words or fewer, and every sentence is true of the code.

## 4. Learn a diagram type

When no reference file applied, revise the page from the user's comments and open it again. A request for a change is another revision. When the user says the page is right, save the diagram type.

Write `references/<type>.md` in `~/Work/skills/design-page`. Give it four parts: when to read the file, what to list, what to draw and where it sits on the page, and what to check. Record rules that are true for every design of that type and that this skill does not already state. Leave the feature's names in the HTML page.

Copy the skill folder to `~/.grok/skills/design-page`, `~/.cursor/skills/design-page`, `~/.config/opencode/skills/design-page`, and `~/.gemini/config/skills/design-page`. Tell the user the type name and the rules saved.

Done when the new file is in the catalog and those installed copies, and a later page of that type can follow it without the feature just drawn.

When the user confirms a change to an existing type's diagram, update that reference the same way. When the change applies to every page, update this `SKILL.md` instead.
