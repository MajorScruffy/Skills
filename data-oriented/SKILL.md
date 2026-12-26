---
name: data-oriented
description: >
  Write data-oriented code — data sheet, batch transforms, tables and IDs.
  Use when the user says data-oriented, DOD, SoA, or /data-oriented, or
  writes a game loop, particles, simulation, renderer, or physics.
---

# Data-oriented

Programs transform data. Know the record count, lifetime, and access pattern
before adding abstractions. Avoid needless allocations and pointer chases.

Apply the full machinery below when data is **hot or large** (loops, batches,
simulations, renderers). Small, cold records (CRUD, UI, one-off config) stay
ordinary code — extra tables, IDs, or SoA there are the bug.

## Process

Answer 1–4 before defining types:

1. **Data sheet** — count (typical, max, cap), bytes, frequency, access
   pattern, hot fields touched together, lifetime, producer → consumer. Reuse
   existing tables first.
2. **Inner loop** — bytes in, bytes out, count. Name it after the bytes
   (`integrate_velocities`, `cull_visible`).
3. **Layout** — homogeneous arrays. AoS when the loop reads most fields; SoA
   when it reads one or two of many; hot fields together, cold elsewhere.
4. **Caps** — pick `MAX_*`, allocate outside the transform, free with
   swap-remove, arena reset, or generational handles.

## Rules

- Unit of work is a batch (`n = 1` still calls the batch API).
- Entities are integer IDs indexing into field tables; wrap IDs in distinct
  types (`data-integrity`) wherever mixing tables would be a bug.
- Presence is a table. Scan the smaller table; partition, then stream.
- Unlike records live in separate arrays, not under a base type.
- Each stage writes a table the next stage reads.

## Output

Code first. Add one line per table when the sheet is not obvious:
`pos n≤4096 stride=12B scan=1/frame`.

If the user asks for objects, write objects and add one line naming the table form.
