---
name: compute-wins
description: Find CPU, RAM, and compute bottlenecks and open a ranked set of PRs. Use when the user asks for a compute bottleneck hunt, a build/CPU/RAM optimization pass, or /compute-wins.
---

# Compute wins

Find where this codebase is bottlenecked by CPU, RAM, or build/compute availability. (For product runtime UX use `10x-win-hunt`; for agent tool waits use `tool-call-wins`.) Each measured win becomes its own PR.

## Evidence

Read agent session history for this repo when any exists: transcripts, local logs, profiles, traces. Then read the code those sessions spent time in.

A bottleneck you will act on has a measurement: what is scarce, which path, how often.

Done when every item on the action list has that measurement.

## PRs

One PR per win, each in its own worktree. The description opens with `COMPUTE WINS`, then:

- Win: the before number and the after number
- Risk: high, medium, or low

Done when every win from Evidence has an open PR.

## Report

List the open PRs largest win first. Within the same win size, low risk comes before high risk. Ask before merging any PR.
