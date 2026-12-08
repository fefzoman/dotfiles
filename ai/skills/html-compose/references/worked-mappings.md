# Worked semantic mappings

These are illustrative selection examples, not content to copy into a user's page.

## C pointers and assignment

Source: `int x = 10; int *p = &x; *p = 20;` plus explanation of dereferencing.
- Definition of object/address/value → `definitions` if several terms; otherwise prose.
- `p` holds an address, pointing to `x` → `topology` with distinct nodes; show the
  pointer's stored address, label the directed edge, and mark addresses illustrative.
- Execution before/after the write → `stepper` (or `before-after` for just two static
  snapshots); `p` stays unchanged while `x` changes. Do not show a copy of `x` in `p`.
- Exact C source → `code`. If explanation compares `p = q` with `*p = *q`, use
  `comparison` for aligned effects or `code-compare` when code is central.
- Array storage → `memory`: cells in increasing index order, explicit terminator if
  present, no extra cell beyond array bounds. Do not imply actual stack addresses.

Bad: cards named Pointer, Address, Value with no relation; a generic arrow between
paragraphs; interactive buttons that merely swap explanatory prose.

## Linux filesystem

- Directory path hierarchy → `hierarchy`; links from multiple directory entries to
  one inode → `topology`, not a tree with duplicate inode objects.
- File permission bit positions → `memory` with labelled bit groups; avoid proportional
  length claims unless real bit widths are shown.
- Commands and output → `code-compare` if comparison helps; otherwise labelled `code`.

## Data pipeline / architecture

- Producer → broker → storage, with labelled payloads → `flow` for a single chain.
- Consumers fan out, retry branches and dead-letter queue → `topology`; use directed
  edges, preserve retries and shared nodes. Use custom SVG if layout requires it.
- Compare delivery guarantees across implementations → `comparison` with common
  dimensions (ordering, duplicates, durability). Do not use arbitrary badge colors.
- Operational events with timestamps → `timeline`; use true timestamps, not invented
  durations. Measured latencies → `bars` only for comparable units and conditions.

## Ordinary prose and lists

A three-paragraph explanation of why a language uses pass-by-value can remain
prose; draw the object relationship where it improves the mental model, not one
card per paragraph. A list of five unrelated caveats remains a list or one callout.
A list of alternatives is not automatically a procedure. A table of facts is
not automatically a chart. In faithful conversion preserve the source's structure.
