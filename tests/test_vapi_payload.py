import os
import unittest
from unittest.mock import patch

from src.vapi_client import Lead, build_vapi_payload


class VapiPayloadTests(unittest.TestCase):
    def test_builds_vapi_payload_with_twilio_phone_number_id(self):
        env = {
            "VAPI_ASSISTANT_ID": "assistant-123",
            "VAPI_PHONE_NUMBER_ID": "phone-number-456",
            "AGENT_NAME": "Asha",
            "AGENT_GENDER": "female",
            "VAPI_VOICE_PROVIDER": "11labs",
            "VAPI_VOICE_ID": "voice-789",
            "PUBLIC_BASE_URL": "https://example.ngrok.app",
        }
        with patch.dict(os.environ, env, clear=False):
            payload = build_vapi_payload(
                Lead(
                    name="Rohan Mehta",
                    phone_number="+919800000010",
                    email="rohan@example.com",
                    loan_amount="5 lakhs",
                    city="Delhi",
                )
            )

        self.assertEqual(payload["assistantId"], "assistant-123")
        self.assertEqual(payload["phoneNumberId"], "phone-number-456")
        self.assertEqual(payload["customer"]["number"], "+919800000010")
        self.assertEqual(payload["customer"]["email"], "rohan@example.com")
        self.assertEqual(payload["assistantOverrides"]["serverUrl"], "https://example.ngrok.app/api/vapi/webhook")
        self.assertEqual(payload["assistantOverrides"]["variableValues"]["product"], "Personal Loan")
        self.assertEqual(payload["assistantOverrides"]["voice"]["provider"], "11labs")
        self.assertEqual(payload["assistantOverrides"]["voice"]["voiceId"], "voice-789")
        self.assertNotIn("model", payload["assistantOverrides"])


if __name__ == "__main__":
    unittest.main()
