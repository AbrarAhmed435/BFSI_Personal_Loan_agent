# Evaluation Report

## Product

Personal Loan

## Rubric Mapping

| Category | Points | Evidence |
|---|---:|---|
| Voice naturalness and quality | 30 | Add MOS scores from at least five reviewers |
| Pronunciation accuracy | 25 | Keyword checks for PAN card, OTP, PIN, CVV, Aadhaar card |
| Script quality and UX | 20 | `docs/personal_loan_script.md` |
| NLU and slot correctness | 15 | `pytest` results for `tests/test_personal_loan_nlu.py` |
| Compliance and privacy | 10 | `docs/compliance_privacy.md` |

## Subjective Listening Scores

| Reviewer | Naturalness 1-5 | Clarity 1-5 | Trust 1-5 | Notes |
|---|---:|---:|---:|---|
| Reviewer 1 | TBD | TBD | TBD | TBD |
| Reviewer 2 | TBD | TBD | TBD | TBD |
| Reviewer 3 | TBD | TBD | TBD | TBD |
| Reviewer 4 | TBD | TBD | TBD | TBD |
| Reviewer 5 | TBD | TBD | TBD | TBD |

## BFSI Keyword Checks

| Keyword | Human pass | ASR hit | Notes |
|---|---|---|---|
| PAN card | TBD | TBD | Indian pronunciation |
| OTP | TBD | TBD | Spell as O T P |
| PIN | TBD | TBD | Spell as P I N |
| CVV | TBD | TBD | Spell as C V V |
| Aadhaar card | TBD | TBD | Indian pronunciation |

## Automated Test Log

Run:

```bash
python3 -m unittest discover -s tests
```

Expected:

- 10+ scripted NLU scenarios pass
- Sensitive data detection passes
- Money normalization passes

## Demo Calls

| Recording | Scenario | Outcome | Sensitive data masked |
|---|---|---|---|
| `recordings/successful_qualification.*` | Qualified lead | Callback booked | Yes |
| `recordings/failure_path.*` | Not qualified or not interested | Closed/escalated | Yes |
| `recordings/objection_callback.*` | Rate objection or busy customer | Callback booked | Yes |
