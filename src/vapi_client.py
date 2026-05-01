from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any

from src.call_store import upsert_call
from src.config import get_setting


VAPI_CALL_URL = "https://api.vapi.ai/call/phone"


@dataclass
class Lead:
    name: str
    phone_number: str
    email: str | None = None
    loan_amount: str | None = None
    city: str | None = None


def build_vapi_payload(lead: Lead) -> dict[str, Any]:
    assistant_id = get_setting("VAPI_ASSISTANT_ID")
    phone_number_id = get_setting("VAPI_PHONE_NUMBER_ID")
    agent_name = get_setting("AGENT_NAME", "Asha")
    agent_gender = get_setting("AGENT_GENDER", "female")
    voice_provider = get_setting("VAPI_VOICE_PROVIDER", "vapi")
    voice_id = get_setting("VAPI_VOICE_ID")
    public_base_url = (get_setting("PUBLIC_BASE_URL") or "").rstrip("/")

    if not assistant_id:
        raise ValueError("VAPI_ASSISTANT_ID is missing. Add it to .env.")
    if not phone_number_id:
        raise ValueError("VAPI_PHONE_NUMBER_ID is missing. Add your Twilio-backed Vapi phone number id to .env.")

    dynamic_variables = {
        "agent_name": agent_name,
        "agent_gender": agent_gender,
        "customer_name": lead.name,
        "customer_phone": lead.phone_number,
        "loan_amount": lead.loan_amount or "",
        "city": lead.city or "",
        "product": "Personal Loan",
    }

    assistant_overrides: dict[str, Any] = {
        "firstMessage": f"Hello, this is {agent_name} calling about your recent interest in a personal loan. Am I speaking with {lead.name}?",
        "variableValues": dynamic_variables,
        "artifactPlan": {
            "recordingEnabled": True,
            "loggingEnabled": True,
            "pcapEnabled": False,
            "transcriptPlan": {
                "enabled": True,
                "assistantName": agent_name,
                "userName": lead.name or "Customer",
            },
        },
    }

    if public_base_url:
        assistant_overrides["serverUrl"] = f"{public_base_url}/api/vapi/webhook"
    if voice_id:
        assistant_overrides["voice"] = {
            "provider": voice_provider,
            "voiceId": voice_id,
        }

    customer = {"number": lead.phone_number, "name": lead.name}
    if lead.email:
        customer["email"] = lead.email

    return {
        "assistantId": assistant_id,
        "phoneNumberId": phone_number_id,
        "assistantOverrides": assistant_overrides,
        "customer": customer,
        "name": "BFSI Personal Loan",
    }


def trigger_call(lead: Lead) -> dict[str, Any]:
    api_key = get_setting("VAPI_API_KEY")
    if not api_key:
        raise ValueError("VAPI_API_KEY is missing. Add it to .env.")

    payload = build_vapi_payload(lead)
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        VAPI_CALL_URL,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "bfsi-personal-loan-agent/1.0",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            response_body = response.read().decode("utf-8")
            data = json.loads(response_body or "{}")
    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"Vapi call failed with HTTP {exc.code}: {error_body}") from exc

    call_id = data.get("id") or data.get("conversation_id")
    upsert_call(
        {
            "id": call_id,
            "product": "Personal Loan",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "started",
            "customer": lead.name,
            "phone": lead.phone_number,
            "outcome": "in_progress",
            "confidence": 0,
            "vapi_response": data,
        }
    )
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description="Trigger a Vapi outbound call for a Personal Loan lead.")
    parser.add_argument("--name", required=True)
    parser.add_argument("--phone", required=True)
    parser.add_argument("--email")
    parser.add_argument("--loan-amount")
    parser.add_argument("--city")
    args = parser.parse_args()

    lead = Lead(
        name=args.name,
        phone_number=args.phone,
        email=args.email,
        loan_amount=args.loan_amount,
        city=args.city,
    )
    print(json.dumps(trigger_call(lead), indent=2))


if __name__ == "__main__":
    main()
