from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from flask import Flask, jsonify, request, send_from_directory

from src.call_store import list_calls, upsert_call
from src.personal_loan_nlu import analyze
from src.privacy import mask_sensitive_text
from src.vapi_fetch import refresh_all_calls, refresh_call
from src.vapi_client import Lead, trigger_call


app = Flask(__name__, static_folder="../dashboard", static_url_path="")


def _message(payload: dict[str, Any]) -> dict[str, Any]:
    message = payload.get("message")
    return message if isinstance(message, dict) else payload


def _status_from_ended_reason(reason: str | None) -> str:
    if reason in {"customer-did-not-answer", "voicemail"}:
        return "not-picked"
    if reason == "customer-busy":
        return "busy"
    if reason:
        return "picked"
    return "in_progress"


@app.get("/")
def dashboard():
    return send_from_directory("../dashboard", "index.html")


@app.get("/api/calls")
def calls_index():
    return jsonify(list_calls())


@app.post("/api/calls/refresh")
def calls_refresh_all():
    return jsonify(refresh_all_calls())


@app.post("/api/calls/<call_id>/refresh")
def calls_refresh_one(call_id: str):
    try:
        return jsonify(refresh_call(call_id))
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.post("/api/calls")
def create_call():
    data = request.get_json(silent=True) or {}
    lead = Lead(
        name=data.get("name") or data.get("customer_name") or "Customer",
        phone_number=data.get("phone_number") or data.get("phone") or data.get("number"),
        email=data.get("email"),
        loan_amount=data.get("loan_amount"),
        city=data.get("city"),
    )
    if not lead.phone_number:
        return jsonify({"error": "phone_number is required"}), 400
    try:
        return jsonify(trigger_call(lead)), 201
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.post("/api/vapi/webhook")
def vapi_webhook():
    payload = request.get_json(silent=True) or {}
    message = _message(payload)
    event_type = message.get("type") or payload.get("type") or "unknown"
    call = message.get("call") if isinstance(message.get("call"), dict) else message
    customer = call.get("customer") if isinstance(call.get("customer"), dict) else {}

    transcript = call.get("transcript") or message.get("transcript") or ""
    summary = call.get("summary") or message.get("summary") or ""
    nlu = analyze(transcript or summary) if (transcript or summary) else None
    ended_reason = call.get("endedReason") or message.get("endedReason")

    record = {
        "id": call.get("id") or message.get("callId") or payload.get("callId"),
        "product": "Personal Loan",
        "timestamp": call.get("startedAt") or datetime.now(timezone.utc).isoformat(),
        "status": _status_from_ended_reason(ended_reason),
        "customer": customer.get("name") or call.get("customerName") or "",
        "phone": customer.get("number") or call.get("customerNumber") or "",
        "duration": call.get("duration") or 0,
        "outcome": nlu.intent if nlu else ("completed" if ended_reason else "in_progress"),
        "confidence": nlu.confidence if nlu else 0,
        "transcript": mask_sensitive_text(transcript),
        "summary": mask_sensitive_text(summary),
        "recording_url": call.get("recordingUrl") or message.get("recordingUrl") or "",
        "event_type": event_type,
        "ended_reason": ended_reason or "",
    }
    return jsonify(upsert_call(record)), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
