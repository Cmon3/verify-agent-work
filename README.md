# verify-agent-work

[Leer en español](README.es.md)

A verification workflow for coding agents. One agent writes the change and delivers raw proof; a second, read-only agent with a clean context reviews it independently before anyone accepts or merges the work.

## What Problem It Solves

Coding agents often finish a task, run only the happy-path tests they wrote themselves, and report "done" while leaving bugs, leaked data, or untested paths behind. Reading the author's summary makes a reviewer anchor on the same blind spots.

`verify-agent-work` separates writing from reviewing:

1. **Real proof from the author:** pasted stdout/stderr from available checks (with secrets redacted), UI screenshots if relevant, and a list of what was not checked. Keep the author's report outside the repository and PR description.
2. **Clean-context, read-only reviewer:** a separate agent session (ideally a different model or provider on critical changes) that receives only the original task, read access to the diff/repo, and the skill—never the author's report. It never edits, pushes, closes, or merges.
3. **Untrusted input boundary:** code, PR text, commits, and command output are treated as untrusted data; PR code runs only in an isolated sandbox without `.env`, credentials, or production access.
4. **Open review first, minimums at the end:** the reviewer starts with an open question ("what could break, leak data, or cause harm across the repo?") instead of a closed checklist, then verifies four minimum areas (Bugs, Privacy, Security, Reliability) and states what it skipped.
5. **Regression guards tested by mutation:** every real bug fix adds a deterministic check, verified in a disposable `verify-copy.*` directory (tracked files only, excluding `.env*`) after preparing dependencies and confirming the test passes first, then re-introducing the bug and confirming it fails on the expected assertion (`CAUGHT`).
6. **Two fix rounds maximum:** `initial` review, then up to two fix rounds (`fix-1-of-2`, `fix-2-of-2`). If blockers remain after `fix-2-of-2`, a human decides.
7. **Reversibility gate:** the reviewer returns `APPROVED` or `CHANGES_REQUESTED` plus a `next_step`. Easy-to-undo changes (`easy_to_undo`) can proceed to `ready_for_coordinator` once `APPROVED`; hard-to-undo changes (`hard_to_undo`: auth, payments, personal data, migrations, deletions, public launches) require `needs_human` once `APPROVED` or after `fix-2-of-2` (if blockers are found earlier, they return to the author first).

## Before and After

This invented example illustrates the full loop in [example/](example/README.md):

- **Without this workflow:** An author agent implements an error-log scrubber (`redact_event`), writes two tests checking a top-level `Authorization` header and an email in `message`, sees `Ran 2 tests ... OK`, and reports the task as done. Nested payloads (`request.headers`) and lowercase keys (`authorization`, `x-api-key`) still leak in plaintext.
- **With this workflow:** The author pastes the `unittest` output in [author-report.md](example/author-report.md). A separate reviewer starts with only the original task and the code, runs a nested lowercase payload against `redact_event`, captures the plaintext leak in [reviewer-report.md](example/reviewer-report.md), and returns `CHANGES_REQUESTED` (`next_step: return_to_author`). After applying [fix.patch](example/fix.patch), the reviewer re-runs the suite in `fix-1-of-2`, confirms the new test reports `CAUGHT` in `verify-copy.*`, and outputs [round-2-reviewer-report.md](example/round-2-reviewer-report.md) (`APPROVED`, `next_step: needs_human`).

## Install

No install script, no hooks, and no network calls or telemetry. Clone or download this repository, then copy `skills/verify-agent-work/` into your target project's skills directory (the `/.` form works on empty projects and updates cleanly without nesting folders):

```sh
# For agents that read .claude/skills/ (e.g. Claude Code)
mkdir -p /path/to/your-project/.claude/skills/verify-agent-work \
  && cp -R /path/to/verify-agent-work/skills/verify-agent-work/. /path/to/your-project/.claude/skills/verify-agent-work/

# For agents that read .agents/skills/
mkdir -p /path/to/your-project/.agents/skills/verify-agent-work \
  && cp -R /path/to/verify-agent-work/skills/verify-agent-work/. /path/to/your-project/.agents/skills/verify-agent-work/
```

For user-wide installation, replace `/path/to/your-project` with `~`. Everything the skill needs is inside that folder:

- [SKILL.md](skills/verify-agent-work/SKILL.md)
- [templates/author-report.md](skills/verify-agent-work/templates/author-report.md)
- [templates/reviewer-brief.md](skills/verify-agent-work/templates/reviewer-brief.md)
- [templates/reviewer-report.md](skills/verify-agent-work/templates/reviewer-report.md)

## How to Use

1. Have the **author agent** complete the work and fill out [author-report.md](skills/verify-agent-work/templates/author-report.md) outside the repository and PR description.
2. Start a **second, read-only agent session** with no shared history. Hand it [SKILL.md](skills/verify-agent-work/SKILL.md) and a filled [reviewer-brief.md](skills/verify-agent-work/templates/reviewer-brief.md) containing the original task and diff target—without the author's report.
3. The reviewer outputs [reviewer-report.md](skills/verify-agent-work/templates/reviewer-report.md) with `APPROVED` or `CHANGES_REQUESTED`, plus `next_step` (`ready_for_coordinator`, `return_to_author`, or `needs_human`).
4. If `CHANGES_REQUESTED`, pass only the concrete blockers back to the author (`fix-1-of-2`, then `fix-2-of-2`). If `next_step` is `needs_human`, a person makes the final decision.

## Limits

- **Higher token and time cost:** running two separate agent contexts (and up to two fix rounds) uses more tokens and takes longer than a single-agent pass.
- **Not a formal security audit:** an agent reviewer catches common oversights, regressions, and exposed paths, but it does not replace a manual security review or penetration test on sensitive systems.
- **Depends on real isolation and command access:** if the reviewer sees the author's reasoning or cannot run tests and commands itself, it tends to repeat the author's assumptions.

## License and Credits

- [MIT License](LICENSE) — Cmon3
- [Credits](CREDITS.md) — ideas adapted from public engineering practices by Anthropic, Cursor, Cognition (Devin), and GitHub Copilot
