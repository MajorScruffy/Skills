---
name: clean-room-test
description: Inline a code path end to end, strip accumulated abstractions, and check whether the from-scratch shape is simpler.
argument-hint: "Optional: file, function, feature, or flow to test"
disable-model-invocation: true
---

# Clean room test

Test whether a target code path is as simple and clean as a from-scratch implementation built without accumulated abstractions. The repository tree stays untouched.

## 1. Trace the flow

Resolve the target file, function, endpoint, feature, or diff from the prompt. If the scope is ambiguous, ask before starting.

Trace from entry point to every observable output (return value, side effect, I/O, persisted state). Include every internal helper, wrapper, trait or interface, adapter, middleware, config indirection, type conversion, and compatibility shim along the path.

Record the **contract**:

- Inputs, outputs, side effects, and invariants
- Real callers outside the flow (public APIs, shared helpers, other call sites, dynamic dispatch)
- External boundaries to keep (stdlib, third-party libraries, framework hooks, real I/O)

Done when the entry point, outputs, external callers, external boundaries, and every internal hop are listed.

## 2. Inline the flow

Flatten the traced flow into one linear, self-contained sequence as working material (keeping repository files untouched).

Replace every internal call site, wrapper, hook, conversion layer, and indirection with the actual code it executes. Keep external boundaries as direct calls. Preserve the full contract from step 1, including reachable error paths and edge cases.

Done when the entire flow reads top to bottom inline, with every internal hop expanded into concrete logic.

## 3. Strip accumulated abstractions

Read the inlined flow as if writing it today from scratch, knowing only the contract.

Cut or collapse every element that exists only because of history, indirection, or speculation:

- Single-use wrappers, pass-throughs, and forwarding layers
- Redundant type conversions, DTOs, or intermediate representations
- Unreachable branches, compatibility shims, and guards already guaranteed by callers or types
- Extension points (interfaces, registries, hooks, strategy objects, flags) with one real implementation or caller
- State, caching, or bookkeeping that computes cleanly inline
- Comments that restate what the code does instead of why

An abstraction survives only when it serves multiple distinct callers today, enforces a real boundary or invariant, or hides substantial complexity rather than delegating lines.

Done when every remaining construct, branch, and type is justified by today's contract.

## 4. Reorganize from scratch

With the stripped flow in front of you, check whether a different organization is clearer than the current one:

- Group code by data flow and natural steps that change together, rather than historical file splits or layer boilerplate.
- Keep straight-line logic straight. Extract a helper or module only when it names a cohesive concept, guards an invariant, isolates an external boundary, or removes real duplication across callers.
- Check whether data structures, ownership, or control flow simplify once old abstractions are gone (for example: flat structs over layered builders, direct returns over callbacks or state flags, early returns over deep nesting).

Verify the reorganized **clean-room shape** against every item in the contract from step 1.

Done when the clean-room shape is minimal, readable top to bottom, and contract-equivalent.

## 5. Report

State a verdict:

- **Clean** — current structure matches the clean-room shape
- **Minor drift** — a few local removals or collapses simplify the flow
- **Over-abstracted** — a from-scratch reorganization meaningfully reduces complexity

Include:

- **Scope and contract** — entry point, outputs, external callers, and boundaries kept
- **Clean-room shape** — concise sketch or code showing the simplified flow and layout
- **What to cut or collapse** — each finding as: `element → why it accumulated → simpler form → why behavior is equivalent` (include risk or caller constraints where relevant)
- **What survived** — abstractions kept and why they earned their place

Confirm the repository tree is unchanged.
