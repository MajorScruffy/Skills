---
name: ci-wins
description: Make CI at least twice as fast and open a ranked set of PRs. Use when the user asks for a CI speed hunt, to speed up CI workflows, or /ci-wins.
---

# CI wins

Make this repo's CI at least twice as fast. Aim for four times.

## Measure

Record the current end-to-end CI wall time from the runs this repo already has. That duration is the baseline.

Done when the baseline is a duration from a real workflow run.

## Cut

Find splits and parallelism. Read the release workflow in `pingdotgg/t3code` for the shape: quality gates first, then platform builds in parallel, then one publish.

When this repo is on stock GitHub Actions, or a runner of that speed, price Blacksmith and Depot against the baseline. A move to another platform waits for the user, with the time and the cost written down.

Done when each idea has a projected wall time against the baseline.

## PRs

One PR per win. The description opens with `CI Win`, then:

1. Immediate: the baseline and the PR branch's workflow duration, as `2m31s -> 1m54s (24% reduction)` with this PR's numbers
2. Thirty days: runs in a normal month times the time saved, plus the dollar savings when the runner price is known
3. Risk: high, medium, or low

Wait for the PR's workflow run before filling line 1.

Done when every win has an open PR whose first three lines are those measurements.

## Report

Rank the PRs largest win first, low risk before high risk inside the same win size. Ask before merging any of them.
