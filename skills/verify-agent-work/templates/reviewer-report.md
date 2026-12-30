# Reviewer Report

- **Target:** `<branch>` @ `<sha>`
- **Review pass:** `initial` | `fix-1-of-2` | `fix-2-of-2`
- **Verdict:** `APPROVED` | `CHANGES_REQUESTED`
- **Reversibility:** `easy_to_undo` | `hard_to_undo`
- **Next step:** `ready_for_coordinator` | `return_to_author` | `needs_human`

## Open Review Findings
- <concrete blockers with reproduction steps and redacted output, or "None">
- **Non-blocking notes (optional):** <minor suggestions that do not block approval, or "None">

## Independent Checks Run
```text
$ <command>
<raw output with secrets redacted>
```

## Minimum Checks (one area per finding)
- **Bugs:** `pass` | `fail` | `n/a` — <reason>
- **Privacy:** `pass` | `fail` | `n/a` — <reason>
- **Security:** `pass` | `fail` | `n/a` — <reason>
- **Reliability:** `pass` | `fail` | `n/a` — <reason>

## Regression Guard Mutation Check
- **Result:** `CAUGHT` | `MISSED` | `n/a`
- **Rule:** Before introducing the bug, install or prepare dependencies in the copy and confirm the test passes; record `CAUGHT` only if it later fails on the expected assertion (an install or missing-module error does not count; if dependencies cannot be prepared, mark `n/a` with the reason).
- **Details:** <temp-copy setup, baseline pass, mutation command, and observed failure/pass; note that CAUGHT proves the test detects the old bug>

## Scope
- **Checked:** <files, flows, and environments inspected>
- **Not checked (and why):** <what was skipped or unavailable>
