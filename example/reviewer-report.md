# Reviewer Report

- **Target:** `example/redact.py` and `example/tests/test_redact.py`
- **Review pass:** `initial`
- **Verdict:** `CHANGES_REQUESTED`
- **Reversibility:** `hard_to_undo`
- **Next step:** `return_to_author`

## Open Review Findings
1. **Case-sensitive header matching:** `redact_event` checks `key in {"Authorization", "Cookie", "X-Api-Key"}`. Lowercase dictionary keys such as `"authorization"` and `"x-api-key"` pass through unredacted.
2. **Only top-level `headers` and `message` are scrubbed:** Nested objects such as `event["request"]["headers"]` and nested text fields such as `event["request"]["body"]` are ignored completely, leaking credentials and emails.
- **Non-blocking notes (optional):** None

## Independent Checks Run
```text
$ python3 -m unittest discover -s example/tests -t example -v
test_masks_email_in_message (tests.test_redact.RedactEventTests) ... ok
test_masks_top_level_headers (tests.test_redact.RedactEventTests) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK

$ PYTHONPATH=example python3 -c 'import json; from redact import redact_event; payload = {"message": "401 from gateway", "request": {"headers": {"authorization": "Basic dXNlcjpwYXNz", "x-api-key": "demo_key_98765"}, "body": "User bob@example.com failed"}}; print(json.dumps(redact_event(payload), indent=2))'
{
  "message": "401 from gateway",
  "request": {
    "headers": {
      "authorization": "Basic dXNlcjpwYXNz",
      "x-api-key": "demo_key_98765"
    },
    "body": "User bob@example.com failed"
  }
}
```

## Minimum Checks (one area per finding)
- **Bugs:** `pass` — existing 2 unit tests pass (`unittest`); lint/typecheck/build `n/a (not configured)`.
- **Privacy:** `fail` — `bob@example.com` in nested `request.body` reaches logs unmasked.
- **Security:** `fail` — lowercase and nested `authorization` and `x-api-key` dictionary keys leak credentials in plaintext.
- **Reliability:** `pass` — stdlib-only, returns a copy without mutating caller input.

## Regression Guard Mutation Check
- **Result:** `n/a`
- **Rule:** Before introducing the bug, install or prepare dependencies in the copy and confirm the test passes; record `CAUGHT` only if it later fails on the expected assertion (an install or missing-module error does not count; if dependencies cannot be prepared, mark `n/a` with the reason).
- **Details:** No fix or regression test submitted yet; in `fix-1-of-2`, verify new tests return `CAUGHT` when re-introducing these bugs in `verify-copy.*`.

## Scope
- **Checked:** `example/redact.py`, `example/tests/test_redact.py`, existing unit tests, and nested/lowercase payload reproduction.
- **Not checked (and why):** External log transport and multi-megabyte payload performance (out of scope for this minimal module); headers inside text strings, emails as dictionary keys, and `{"name", "value"}` header objects (explicitly out of task scope).
