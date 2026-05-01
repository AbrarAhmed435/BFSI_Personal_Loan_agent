# BFSI Personal Loan Voice Agent

Production-style demo package for an outbound BFSI voice agent that qualifies Personal Loan leads only.

## Scope

This repository narrows the provided BFSI problem statement to one product:

- Product: Personal Loan
- Required language: English
- Optional utterances: Hindi / English-Hindi code mix, marked in the script
- Sensitive data: never collect or store full Aadhaar, PAN, card number, CVV, PIN, or OTP

## Run Locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 -m unittest discover -s tests
python3 src/personal_loan_nlu.py --text "I need a personal loan of 5 lakhs for home renovation"
```

## Configure Vapi Calling

Copy `.env.example` to `.env` and fill:

```bash
cp .env.example .env
```

Required values:

- `VAPI_API_KEY`: Vapi private API key
- `VAPI_ASSISTANT_ID`: Vapi assistant ID for the Personal Loan agent
- `VAPI_PHONE_NUMBER_ID`: Vapi phone number ID for your Twilio-backed number
- `VAPI_VOICE_PROVIDER`: voice provider for overrides, for example `11labs` for ElevenLabs-style cloned voice IDs
- `VAPI_VOICE_ID`: Vapi Voice Library ID for your cloned voice
- `PUBLIC_BASE_URL`: public URL for this app when receiving webhooks, for example an ngrok URL

In Vapi, the Twilio number should be connected/imported so Vapi gives you a `phoneNumberId`. The outbound call payload uses that ID.

## Start The Local API

```bash
python3 -m src.app
```

Dashboard:

```text
http://localhost:8000
```

Trigger a call:

```bash
python3 -m src.vapi_client --name "Rohan Mehta" --phone "+919800000010" --loan-amount "5 lakhs" --city "Delhi"
```

Or by API:

```bash
curl -X POST http://localhost:8000/api/calls \
  -H "Content-Type: application/json" \
  -d '{"name":"Rohan Mehta","phone_number":"+919800000010","loan_amount":"5 lakhs","city":"Delhi"}'
```

## Repository Map

- `docs/personal_loan_script.md`: full voice script with pause points
- `docs/vapi_system_prompt.md`: Vapi system prompt used during live calls
- `data/intents_slots.json`: intent taxonomy, slots, sample utterances, and normalization rules
- `src/personal_loan_nlu.py`: simple deterministic NLU mapper for tests and demo evidence
- `src/vapi_client.py`: outbound Vapi call client using your Twilio-backed `VAPI_PHONE_NUMBER_ID`
- `src/app.py`: Flask API, Vapi webhook receiver, and dashboard server
- `tests/test_personal_loan_nlu.py`: automated test harness with 10 scenarios
- `dashboard/index.html`: stakeholder dashboard with filters, analytics, transcript, and masked audio replay controls
- `evaluation/evaluation_report.md`: evaluation template and keyword checks
- `docs/compliance_privacy.md`: masking, retention, consent, and secure-input handling
- `docs/platform_config.md`: ASR, TTS, NLU, and orchestration configuration notes
- `recordings/README.md`: where to place masked demo recordings

## Demo Evidence Checklist

- Source code and run instructions: this README
- Voice consent: add completed consent note in `docs/compliance_privacy.md`
- Personal Loan script: `docs/personal_loan_script.md`
- Intent and slot mapping: `data/intents_slots.json`
- Dashboard: `dashboard/index.html`
- Test harness: `tests/test_personal_loan_nlu.py`
- Demo recordings: add three masked recordings under `recordings/`
- Evaluation report: `evaluation/evaluation_report.md`

## Notes

Use fictitious customer data in all demos. Mask identifiers in transcripts and recordings.
