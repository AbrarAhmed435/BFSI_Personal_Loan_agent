# Compliance and Privacy Notes

## Demo Data

Use only fictitious customer data in demos, logs, screenshots, and recordings.

Examples:

- Name: Rohan Mehta
- Phone: +91 90000 00001
- PAN: ABCXX1234X
- Aadhaar: XXXX-XXXX-1234
- Card: XXXX-XXXX-XXXX-1111
- OTP: simulated only, never collected

## Sensitive Data Rules

- Do not request or store full PAN, Aadhaar, card number, CVV, PIN, or OTP.
- If the customer starts sharing sensitive data, interrupt politely and redirect.
- Use masked forms in transcripts and logs.
- For any future production integration, collect sensitive inputs only through approved secure channels such as bank-hosted forms, DTMF tokenization, or encrypted customer portals.

## Masking Rules

- PAN: keep at most last 4 characters, example `XXXXXX234X`
- Aadhaar: keep last 4 digits, example `XXXX-XXXX-1234`
- Card number: keep last 4 digits, example `XXXX-XXXX-XXXX-1111`
- Phone: mask middle digits in public logs, example `+91 98XXXXXX10`
- Email: mask local part, example `r***@example.com`

## Retention

- Demo logs should be deleted after evaluation.
- Production logs should define a retention window, access controls, and deletion workflow.
- Audio recordings should be masked or clipped before sharing.

## Voice Consent

Only clone your own voice. Add a signed consent note before submission:

"I consent to the use of my recorded voice sample for this BFSI Personal Loan voice-agent demo. I confirm that no other person's voice has been cloned."
