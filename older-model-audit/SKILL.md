---
name: older-model-audit
description: Inspect code as if written by an older model to uncover critical mistakes and outdated practices.
argument-hint: "Optional: directory, module, or file scope to inspect"
disable-model-invocation: true
---

# Older model audit

This code was written by an older model, so it does not follow today's best practices and likely contains subtle mistakes. Review it skeptically: question existing choices instead of assuming they are intentional. The repository tree stays untouched.

## 1. Scope and stack

Resolve the target directory, module, or files from the prompt; otherwise inspect the whole repository. Skip vendored dependencies, lockfiles, and build output.

Read manifests, configs, and runtime/framework versions so every recommendation matches the actual stack and today's current practices.

Done when the in-scope files and active stack versions are listed.

## 2. Inspect skeptically

Read every in-scope source file and test file completely.

Look for **critical mistakes** first:

- Correctness and edge-case bugs (wrong state transitions, off-by-one, bad defaults, silent truncation, timezone/encoding/precision bugs)
- Security flaws (injection, missing auth/authz, path traversal, SSRF, unsafe deserialization, leaked secrets, weak crypto)
- Concurrency, async, and lifecycle bugs (races, deadlocks, unhandled rejections, leaked handles or timers, missing cancellation)
- Error handling and data integrity (swallowed errors, broad catches, missing boundary validation, partial writes, non-atomic updates)
- Faulty tests (tests that assert the wrong contract, mock away the behavior under test, or cannot fail)

Look for **outdated practices and improvements** next:

- Deprecated APIs, obsolete idioms, or manual code replacing current standard-library or framework features
- Weak typing, casts, implicit conversions, or loose contracts that hide invalid states
- Poor structure, tight coupling, duplicated logic, or brittle workarounds
- Missing observability, operational safeguards, or test coverage on risky paths

Done when every in-scope file has been read and each candidate records file, lines, bucket, and concrete evidence.

## 3. Verify findings

Trace callers, configs, types, and tests before claiming a bug. Check current documentation when flagging an API or framework pattern as outdated.

Drop false positives that callers, types, or framework guarantees prevent. Label anything that still depends on runtime context as needing verification.

Done when every remaining finding cites a concrete failure mode or current-practice gap.

## 4. Report

Group findings into two sections, ordered by severity within each:

1. **Critical mistakes** — bugs, security flaws, data corruption, concurrency and error-handling failures
2. **Needs improvement** — outdated patterns, weak contracts, maintainability, observability, and test gaps

For each finding, include:

- Severity (`critical`, `high`, `medium`, or `low`) and `file:line`
- What is wrong and why the older approach fails or falls short
- Concrete fix matching today's best practices for this stack

Close with a short health summary (biggest risks first) and confirm the repository tree is unchanged.
