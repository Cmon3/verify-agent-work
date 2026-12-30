import copy
import re

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
BEARER_RE = re.compile(r"Bearer\s+[A-Za-z0-9._-]+")
SENSITIVE_HEADERS = {"Authorization", "Cookie", "X-Api-Key"}


def _mask_text(value: str) -> str:
    masked = EMAIL_RE.sub("[EMAIL]", value)
    return BEARER_RE.sub("Bearer [REDACTED]", masked)


def redact_event(event: dict) -> dict:
    """Scrub emails, Bearer tokens, and sensitive headers from an error event."""
    cleaned = copy.deepcopy(event)

    if isinstance(cleaned.get("message"), str):
        cleaned["message"] = _mask_text(cleaned["message"])

    headers = cleaned.get("headers")
    if isinstance(headers, dict):
        for key in list(headers.keys()):
            if key in SENSITIVE_HEADERS:
                headers[key] = "[REDACTED]"

    return cleaned
