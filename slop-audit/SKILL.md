---
name: slop-audit
description: Read the whole repo for generated junk and deliver a report without modifying files. Use when the user asks for a slop audit, a whole-repo dead/generated code report, or /slop-audit.
---

# Slop audit

Produce a report of generated junk in this repo. The repository tree stays untouched.

## Catalog

Start from these types:

- a test that cannot fail
- a wrapper that only delegates
- a comment that repeats the code
- legacy support
- a branch for a case that cannot happen
- the same logic written more than once

Search for documented cases of model-generated code. Add a type when the documented case is a different pattern.

Done when the list holds the seed types and every different pattern the search found.

## Read

Read every source file and every test file, the whole file. Skip vendored dependencies, lockfiles, and build output. Match each file against the catalog.

Done when every remaining file has been read, and each match records the file, the lines, and the type.

## Prove

Give each match to a second agent whose job is to prove the code is needed. Check imports, config, entry points, build scripts, dynamic loading, and code that other people install or fork.

Drop a match the second agent proves is needed. Merge what remains so each line sits in one group.

Done when every match has a verdict.

## Report

For each remaining group: the type, where it is, how many lines can go, and the risk of removing it (high, medium, or low). Name any real bug found while reading, with the file and the line. Deliver the report.
