# Platform Configuration

Fill exact providers and versions used in the final demo.

## Demo Stack

- Calling orchestration: Vapi outbound call API
- Phone number: Twilio number connected to Vapi through `VAPI_PHONE_NUMBER_ID`
- ASR: configured in the Vapi assistant
- TTS / voice clone: configured in the Vapi assistant
- NLU: `src/personal_loan_nlu.py` for deterministic test harness; production LLM/NLU provider to be filled
- Model override: Google Gemini 2.5 Flash in the Vapi payload unless assistant defaults override it
- Dashboard: Flask-served dashboard in `dashboard/index.html`

## Key Configuration Choices

- English required; Hindi / code-mixed utterances optional
- Logging enabled with masking before display
- Recording enabled only for demo calls with fictitious data
- No plain-text storage of OTP, PIN, CVV, full PAN, full Aadhaar, or full card numbers
- Vapi webhook URL: `{PUBLIC_BASE_URL}/api/vapi/webhook`

## Latency Evidence

Record:

- ASR partial latency
- TTS first-audio latency
- NLU classification latency
- End-to-end response latency
