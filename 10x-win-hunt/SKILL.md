---
name: 10x-win-hunt
description: Hunt the runtime for a measured 10x win and open a ranked set of PRs. Use when the user asks for a 10x win hunt, a runtime performance hunt (startup, rendering, network, database, memory, background work), or /10x-win-hunt.
---

# 10x win hunt

A 10x or larger performance win is hiding in the runtime. Find it by measuring. File the smaller wins on the way.

## Scope

Product runtime latency and memory (startup, rendering, network, database, background work), chasing ≥10x wins. Use `cost-wins` for spend/waste, `compute-wins` for CPU/RAM/build bottlenecks, `tool-call-wins` for agent tool waits, and `ci-wins` for CI wall time.

## Hunt

Send subagents across startup, rendering, network, database, memory, and background work. A candidate carries a measurement of what that path does today.

When a candidate is real, give it a subagent and a worktree. That agent builds the fix, measures before and after, and runs the bad conditions this product actually has: huge accounts, slow networks, old devices, a dropped connection.

Done when that pass has a measured fix, or a written reason the candidate failed the measurement.

## PRs

One PR per surviving win. The description opens with `10WH (10x Win Hunt)`, then:

- Win: the before number and the after number
- Risk: high, medium, or low

Send any PR above low risk back to the agent that owns it. Keep the lower risk when the after number still holds. Keep the original risk when the lower risk costs the win.

## Again

The next pass hunts the same surfaces for a win larger than the best one already open.

A pass that does not beat that best ends the hunt. Deliver the rank: largest win first, and within the same win size, low risk before high risk. Ask before merging any PR.
