---
name: cost-wins
description: Cut spend and user wait, one measured PR per win. Use when the user asks for a cost hunt, to reduce cloud/database spend or waste, or /cost-wins.
---

# Cost wins

Find what costs money or makes users wait. Ship the ideas that survive an attempt to disprove them.

## Find

Look for repeated database trips, queries that fetch more than they use, missing caches, huge payloads, noisy logs, and jobs that run when nobody needs them. Read provider dashboards and bills when this repo or the environment can reach them. When a bill or a provider is missing, ask the user before putting a dollar figure on the idea.

Done when each idea names the cost or the wait with a number from the code, a trace, or a bill.

## Disprove

Hand each idea to a separate agent whose job is to prove it wrong. Build the ideas that are still standing.

Done when every idea is either refuted, with the reason, or still standing.

## PRs

One small PR per survivor, each in its own worktree, with a watcher until CI is green and review comments are handled. The description opens with `COST WINS`, then:

- Win: the before number and the after number
- Risk: high, medium, or low

Ask before merging any PR. Flag billing, auth, migrations, and deleting data explicitly.

## Again

When the list is empty, ask a fresh subagent how else to trim database trips, and run Find through PRs on what it returns.

Stop when two rounds in a row ship nothing. Rank open PRs largest win first, low risk before high risk inside the same win size.
