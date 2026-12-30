# Minimal Example: Log Redactor

This invented, zero-dependency Python example shows how an agent can report "tests pass" while leaving a real leak behind, how an independent reviewer catches it, and how the fix is verified by mutation.

Note: In real workflows, store the author report outside the repository and PR description so the reviewer never sees it. Both reports live inside `example/` here only as static sample artifacts.

## Scenario

Task given to the author:

> Implement `redact_event(event)` to strip secrets and personal data from parsed Python event payloads before writing diagnostic logs: mask email addresses and `Bearer` tokens inside string values, and redact `Authorization`, `Cookie`, and `X-Api-Key` dictionary keys (case-insensitive) at any dict/list depth. Out of scope: headers written inside text strings (including serialized JSON strings), email addresses used as dictionary keys, and `{"name": ..., "value": ...}` header objects.

## Files

- `redact.py`: the author's initial implementation (checks only top-level `headers` with exact-case keys and only masks `message`).
- `tests/test_redact.py`: the author's unit tests (cover only the two happy paths).
- `author-report.md`: the author's handoff using the Author Report template.
- `reviewer-report.md`: the `initial` reviewer report catching the leaks (`CHANGES_REQUESTED`).
- `fix.patch`: the `fix-1-of-2` patch adding recursive dict/list scrubbing for sensitive header dictionary keys, emails, and case-insensitive `Bearer` tokens, plus regression tests.
- `round-2-reviewer-report.md`: the `fix-1-of-2` reviewer report (`APPROVED`, `next_step: needs_human`, mutation `CAUGHT`).

## Run It Yourself (From Repository Root)

1. Run what the author ran:

```sh
python3 -m unittest discover -s example/tests -t example -v
```

2. Run the reproduction check from `reviewer-report.md`:

```sh
PYTHONPATH=example python3 -c 'import json; from redact import redact_event; payload = {"message": "401 from gateway", "request": {"headers": {"authorization": "Basic dXNlcjpwYXNz", "x-api-key": "demo_key_98765"}, "body": "User bob@example.com failed"}}; print(json.dumps(redact_event(payload), indent=2))'
```

The nested `authorization`, `x-api-key`, and `bob@example.com` values remain in plaintext.

3. Run Round 2 (`fix-1-of-2`) and the `CAUGHT` mutation check in a safe disposable copy:

```sh
REVIEW_COPY=$(mktemp -d "${TMPDIR:-/tmp}/verify-copy.XXXXXX") || exit 1
cp -R example/. "$REVIEW_COPY/"
(cd "$REVIEW_COPY" && patch -p1 < fix.patch && python3 -m unittest discover -s tests -v)
cp example/redact.py "$REVIEW_COPY/redact.py"
(cd "$REVIEW_COPY" && python3 -m unittest discover -s tests -v) || echo "MUTATION_RESULT=CAUGHT"
case "$REVIEW_COPY" in *..*) exit 1 ;; */verify-copy.*) [ -d "$REVIEW_COPY" ] && rm -rf -- "$REVIEW_COPY" ;; *) exit 1 ;; esac
```
