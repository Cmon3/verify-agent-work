import unittest
from redact import redact_event


class RedactEventTests(unittest.TestCase):
    def test_masks_top_level_headers(self):
        event = {
            "message": "Upstream timeout",
            "headers": {
                "Authorization": "Bearer demo_tok_12345",
                "X-Request-Id": "req-42",
            },
        }
        result = redact_event(event)
        self.assertEqual(result["headers"]["Authorization"], "[REDACTED]")
        self.assertEqual(result["headers"]["X-Request-Id"], "req-42")

    def test_masks_email_in_message(self):
        event = {"message": "Login failed for alice@example.com"}
        result = redact_event(event)
        self.assertEqual(result["message"], "Login failed for [EMAIL]")


if __name__ == "__main__":
    unittest.main()
