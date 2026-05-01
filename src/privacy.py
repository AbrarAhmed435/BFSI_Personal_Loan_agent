from __future__ import annotations

import re


def mask_sensitive_text(text: str | None) -> str:
    if not text:
        return ""
    masked = str(text)
    masked = re.sub(r"\b[A-Z]{5}\d{4}[A-Z]\b", "XXXXXX234X", masked)
    masked = re.sub(r"\b\d{4}\s?\d{4}\s?\d{4}\b", "XXXX-XXXX-1234", masked)
    masked = re.sub(r"\b(?:\d[ -]?){13,19}\b", "XXXX-XXXX-XXXX-1111", masked)
    masked = re.sub(r"\b(otp|pin|cvv)\s*(?:is|:)?\s*\d{3,8}\b", r"\1 [MASKED]", masked, flags=re.IGNORECASE)
    return masked


def mask_phone(phone: str | None) -> str:
    digits = "".join(ch for ch in str(phone or "") if ch.isdigit())
    if len(digits) < 8:
        return str(phone or "")
    country = "+91 " if digits.startswith("91") and len(digits) == 12 else ""
    local = digits[-10:]
    return f"{country}{local[:2]}XXXXXX{local[-2:]}"
