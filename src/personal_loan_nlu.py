from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, asdict
from typing import Any


SENSITIVE_PATTERNS = [
    r"\botp\s*(?:is|:)?\s*\d{4,8}\b",
    r"\bpin\s*(?:is|:)?\s*\d{3,6}\b",
    r"\bcvv\s*(?:is|:)?\s*\d{3,4}\b",
    r"\b\d{4}\s?\d{4}\s?\d{4}\b",
    r"\b\d{13,19}\b",
]


@dataclass
class NLUResult:
    intent: str
    confidence: float
    slots: dict[str, Any]
    compliance_action: str | None = None


def normalize_money(text: str) -> int | None:
    clean = text.lower().replace(",", " ")
    numeric = re.search(r"\b(\d+(?:\.\d+)?)\s*(lakh|lakhs|lac|lacs|k|thousand)?\b", clean)
    if numeric:
        value = float(numeric.group(1))
        unit = numeric.group(2)
        if unit in {"lakh", "lakhs", "lac", "lacs"}:
            return int(value * 100000)
        if unit in {"k", "thousand"}:
            return int(value * 1000)
        if value >= 1000:
            return int(value)

    words = {
        "one lakh": 100000,
        "two lakh": 200000,
        "three lakh": 300000,
        "four lakh": 400000,
        "five lakh": 500000,
        "six lakh": 600000,
        "seven lakh": 700000,
        "eight lakh": 800000,
        "nine lakh": 900000,
        "ten lakh": 1000000,
        "pachaas hazaar": 50000,
        "sattar hazaar": 70000,
        "ek lakh": 100000,
    }
    for phrase, amount in words.items():
        if phrase in clean:
            return amount
    return None


def classify_intent(text: str) -> tuple[str, float]:
    clean = text.lower()
    if any(re.search(pattern, clean) for pattern in SENSITIVE_PATTERNS):
        return "sensitive_data_attempt", 0.98
    if any(phrase in clean for phrase in ["not interested", "do not need", "don't need", "close this", "nahi chahiye"]):
        return "deny_interest", 0.92
    if any(phrase in clean for phrase in ["call me", "busy", "later", "tomorrow", "after", "baad mein"]):
        return "callback_request", 0.9
    if any(phrase in clean for phrase in ["interest rate", "rate", "processing fee", "emi", "charges"]):
        return "ask_interest_rate", 0.88
    if re.search(r"\b(advisor|human|person|specialist)\b", clean) or "agent se" in clean:
        return "human_escalation", 0.9
    if any(phrase in clean for phrase in ["salaried", "self employed", "self-employed", "business", "private job", "job karta"]):
        return "provide_employment", 0.86
    if any(phrase in clean for phrase in ["salary", "income", "earn", "monthly", "per month"]):
        return "provide_income", 0.86
    if any(phrase in clean for phrase in ["emi", "credit card", "dues", "car loan", "no loans"]):
        return "provide_existing_obligations", 0.84
    if normalize_money(clean) and any(phrase in clean for phrase in ["loan", "need", "amount", "chahiye", "looking"]):
        return "provide_loan_amount", 0.88
    if any(phrase in clean for phrase in ["yes", "interested", "personal loan", "loan chahiye", "looking for a loan"]):
        return "confirm_interest", 0.82
    return "unknown", 0.35


def extract_slots(text: str) -> dict[str, Any]:
    clean = text.lower()
    slots: dict[str, Any] = {}

    money = normalize_money(clean)
    if money:
        if any(word in clean for word in ["salary", "income", "earn", "monthly", "per month"]):
            slots["monthly_income"] = money
        else:
            slots["loan_amount"] = money

    if "salaried" in clean or "private job" in clean or "job karta" in clean:
        slots["employment_type"] = "salaried"
    elif "self employed" in clean or "self-employed" in clean:
        slots["employment_type"] = "self_employed"
    elif "business" in clean:
        slots["employment_type"] = "business_owner"

    purpose_map = {
        "medical": "medical",
        "education": "education",
        "wedding": "wedding",
        "travel": "travel",
        "renovation": "home_renovation",
        "debt": "debt_consolidation",
    }
    for token, value in purpose_map.items():
        if token in clean:
            slots["loan_purpose"] = value
            break

    callback = re.search(r"\b(tomorrow|today|after\s+\d+\s*(?:pm|am)?|at\s+\d+\s*(?:pm|am)?)\b", clean)
    if callback:
        slots["callback_time"] = callback.group(1)

    if "pan" in clean or "aadhaar" in clean or "aadhar" in clean:
        slots["document_readiness"] = any(word in clean for word in ["yes", "have", "available"])

    return slots


def analyze(text: str) -> NLUResult:
    intent, confidence = classify_intent(text)
    compliance_action = None
    if intent == "sensitive_data_attempt":
        compliance_action = "interrupt_and_warn_do_not_store_sensitive_data"
    return NLUResult(intent=intent, confidence=confidence, slots=extract_slots(text), compliance_action=compliance_action)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True)
    args = parser.parse_args()
    print(json.dumps(asdict(analyze(args.text)), indent=2))


if __name__ == "__main__":
    main()
