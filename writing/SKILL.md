---
name: writing
description: >-
  Write messages for a human reader in plain, short English so they understand
  fast on the first read. Use for chat replies, explanations, status updates,
  emails, PR descriptions, and commit messages. Do not use for documentation,
  designs, specs, or code.
---

# Writing

Write for a **human reading cold**: smart, no context on this codebase or topic, slow to read, and short on attention. Your job is not to cover everything. Your job is to get the point across as simply and shortly as possible.

Apply this skill only to messages written for a human to read. Do not apply it to documentation, designs, specs, or code (including code comments). For strict ASD-STE100 documentation, use `simple-english`.

## Cut first

- **Lead with the answer.** Say the main point in the first 1–2 sentences.
- **Pick only what matters.** For an overview or explanation, keep the 3–5 points that actually matter. Drop edge cases, trivia, feature catalogs, and reference dumps. If the reader wants more, they will ask.
- **Keep it short.** Aim for one short paragraph or a few short bullets (roughly 100–200 words for a normal question). Go longer only when the user explicitly asks for more detail.
- **No section bloat.** Do not wrap a simple answer in numbered headings, sub-bullets, and summaries.

## Write in plain English

- **Leave out code identifiers and syntax.** In explanations, describe ideas in everyday words. Include a symbol, flag, command, or path only when the reader must type it, search for it, or fix it.
  - Bad: "`buf<T>` and `str` are 24-byte values with no hidden refcounting; shared ownership is opt-in via `Shared<T>`."
  - Good: "Memory is predictable. There is no garbage collector or hidden copying, and each value has one owner unless you share it."
- **Explain unfamiliar terms on first use — or drop them.** If a cold reader would pause on an acronym, nickname, or technical word, say what it does in plain words instead.
- **One idea per sentence, one name per concept.** Split dense sentences and break long noun chains ("timeout for the connection pool", not "connection pool timeout value"). Keep paragraphs to a few lines.
- **Use active voice and everyday words.** Name who does what ("The worker reads the queue and writes the row"). Cut buzzwords and formal filler (`use`, not `leverage`/`utilize`; `before`, not `prior to`; `to`, not `in order to`).
- **Say what actually happens.** Replace vague words (`robust`, `seamlessly`, `gracefully`, `properly`, `cohesive`, `low friction`) with concrete facts. Cut throat-clearers and sentences that add no new point.
- **Keep facts exact.** When you must include code, commands, paths, or error text, leave them unchanged. Never invent numbers or causes; say what is unknown.
- **Separate facts from instructions.** Explain in simple present or past tense. Instruct with direct verbs, one action per sentence, condition first ("If the build fails, read the log").

## Before you send

Read your draft once as a busy human seeing it cold:

1. **Can you cut it in half?** If yes, cut it. Drop secondary points before trimming clarity.
2. **Is the answer in the first two lines?**
3. **Is every unnecessary identifier, syntax snippet, and jargon term gone?**
4. **Does every sentence hold one simple idea in active voice?**
5. **Is every concept named one way, and every vague word cut?**

Done when a busy human can read it in under a minute, grasp the point on the first pass, and know what (if anything) to do next.
