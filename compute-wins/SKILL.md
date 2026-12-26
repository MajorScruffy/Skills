---
name: compute-wins
description: Find CPU, RAM, and compute bottlenecks and open a ranked set of PRs.
disable-model-invocation: true
---

# Compute wins

Find where this codebase, or the way agents work in it, is bottlenecked by CPU, RAM, or compute availability. Each measured win becomes its own PR.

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

List the open PRs largest win first. Within the same win size, low risk comes before high risk. That list is the end of the hunt.
