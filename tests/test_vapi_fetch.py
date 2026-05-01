import unittest

from src.vapi_fetch import _extract_transcript


class VapiFetchTests(unittest.TestCase):
    def test_extracts_direct_transcript(self):
        self.assertEqual(_extract_transcript({"transcript": "agent: hello"}), "agent: hello")

    def test_extracts_artifact_messages_transcript(self):
        transcript = _extract_transcript(
            {
                "artifact": {
                    "messages": [
                        {"role": "assistant", "message": "Hello"},
                        {"role": "user", "message": "I need a loan"},
                    ]
                }
            }
        )
        self.assertIn("assistant: Hello", transcript)
        self.assertIn("user: I need a loan", transcript)


if __name__ == "__main__":
    unittest.main()
