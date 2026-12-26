---
name: data-integrity
description: >
  Enforce data correctness and integrity with strict types, boundary parsing,
  and storage invariants. Use when designing schemas, modeling domain state,
  writing stateful code, or hardening validation and error paths.
---

# Data integrity

Make invalid states unrepresentable. Push every check as early as the stack
allows: types first, boundary parsing second, storage constraints third,
explicit runtime failures last.

## Process

Run steps 1–4 for code that creates, transforms, or persists meaningful state.

1. **Model the state** — define the domain types before the logic. Replace
   bags of optional fields and boolean flags with tagged unions (sum types).
   Wrap identifiers, units, and currencies in distinct types (`UserId` vs
   `OrderId`, cents vs dollars). Represent valid transitions and preconditions
   in types where the language supports it (state types, non-empty collections).
   Done when every illegal state in the requirements cannot be constructed.
2. **Parse at the boundary** — accept untrusted shapes (HTTP, JSON, CLI, env
   vars, raw DB rows) only at the edge. Parse once into typed domain values;
   reject invalid input immediately with an explicit error. Pass only parsed
   types into core logic.
   Done when core functions never accept or re-parse raw unvalidated input.
3. **Guard what types cannot see** — mirror invariants in storage with
   constraints (`NOT NULL`, `UNIQUE`, `FOREIGN KEY`, `CHECK`). Wrap multi-step
   writes in transactions, make retried writes idempotent, and guard concurrent
   updates (atomic conditional updates, versioning, or locks).
   Done when crashes, retries, and concurrent requests cannot leave partial or
   corrupt state.
4. **Tighten the checks** — use the repo's strictest compiler, type-checker,
   and linter rules on touched code (and propose stricter flags when missing
   in new code). Fix type errors by refining the model or boundary.
   Done when the strictest checks pass without added escape hatches.

## Rules

- **Parse, don't validate.** Return a stronger type so callers cannot forget
  the check.
- **No escape hatches.** When a strict check fails, narrow the type or return
  an error — do not add casts, untyped holes (`any`), force-unwraps, lint
  suppressions, or dummy fallback values to silence the checker.
- **Fail loudly.** Report missing, corrupt, or unreachable data with context
  instead of swallowing errors or substituting defaults (`0`, `""`, `null`,
  empty list).
- **Single source of truth.** Store each fact once and derive views; duplicate
  copies drift.
- **Exact representations.** Keep units and time zones explicit. Avoid lossy
  types for exact domains (such as floats for money or naive local times for
  instants).
- **Exhaustive handling.** Match every variant of a sum type explicitly so new
  cases break compilation instead of falling into a default branch.

## Boundaries

- Match strictness to the cost of bad data. Apply full rigor to core records,
  schemas, money, permissions, and state transitions. Keep quick scripts,
  caches, and best-effort telemetry proportional.
- Apply strictness to new and modified code. Do not rewrite unrelated legacy
  files or loosen existing types to avoid a boundary error.
- This skill governs **correctness and invariants**, not memory layout. Use
  `data-oriented` for batch transforms and SoA/AoS layout — and wrap its raw
  integer IDs in distinct types wherever mixing tables would be a bug.
