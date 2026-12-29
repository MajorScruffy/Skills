---
name: tool-call-wins
description: Find slow agent tool calls and open a ranked set of PRs. Use when the user asks to hunt slow agent tool waits in the harness, or /tool-call-wins.
---

# Tool call wins

Find tool calls the agents in this repo wait on. Each measured win becomes its own PR.

## Scope

This hunt is the agent harness in this repo: the tools an agent invokes and the time spent waiting on them. When this repo has no agent tools, say so and stop.

## Evidence

From session history, traces, and the tool implementations, record where the wait goes: which tool, how long, how often. Mark the waits a change could cut by about ten times.

Done when every item on the action list has a wait measurement.

## PRs

One PR per win, each in its own worktree. The description opens with `TOOL CALL WINS`, then:

- Win: the before number and the after number
- Risk: high, medium, or low

Done when every win from Evidence has an open PR.

## Report

List the open PRs largest win first. Within the same win size, low risk comes before high risk. Keep the ten-times mark on the PRs that have it. Ask before merging any PR.
