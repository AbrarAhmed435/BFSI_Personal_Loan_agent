from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request
from typing import Any

from src.call_store import list_calls, upsert_call
from src.config import get_setting
from src.personal_loan_nlu import analyze
from src.privacy import mask_sensitive_text


VAPI_CALL_DETAIL_URL = "https://api.vapi.ai/call/{call_id}"


def _first_present(data: dict[str, Any], keys: list[str]) -> Any:
    for key in keys:
        value = data.get(key)
        if value not in (None, ""):
            return value
    return None


def _extract_transcript(call: dict[str, Any]) -> str:
    transcript = _first_present(call, ["transcript", "transcriptText"])
    if transcript:
        return str(transcript)

    artifact = call.get("artifact")
    if isinstance(artifact, dict):
        transcript = _first_present(artifact, ["transcript", "transcriptText"])
        if transcript:
            return str(transcript)
        messages = artifact.get("messages")
        if isinstance(messages, list):
            lines = []
            for message in messages:
                if not isinstance(message, dict):
                    continue
                role = message.get("role") or message.get("speaker") or "speaker"
                text = message.get("message") or message.get("content") or message.get("text")
                if text:
                    lines.append(f"{role}: {text}")
            if lines:
                return "\n".join(lines)

    messages = call.get("messages")
    if isinstance(messages, list):
        lines = []
        for message in messages:
            if not isinstance(message, dict):
                continue
            role = message.get("role") or message.get("speaker") or "speaker"
            text = message.get("message") or message.get("content") or message.get("text")
            if text:
                lines.append(f"{role}: {text}")
        if lines:
            return "\n".join(lines)

    return ""


def _status_from_call(call: dict[str, Any]) -> str:
    ended_reason = call.get("endedReason") or ""
    status = call.get("status") or ""
    if ended_reason in {"customer-did-not-answer", "voicemail"}:
        return "not-picked"
    if ended_reason == "customer-busy":
        return "busy"
    if ended_reason or status == "ended":
        return "picked"
    if status in {"queued", "ringing", "in-progress", "in_progress"}:
        return "in_progress"
    return status or "in_progress"


def _extract_recording_url(call: dict[str, Any]) -> str:
    recording_url = _first_present(call, ["recordingUrl", "stereoRecordingUrl"])
    if recording_url:
        return str(recording_url)
    artifact = call.get("artifact")
    if isinstance(artifact, dict):
        recording_url = _first_present(artifact, ["recordingUrl", "stereoRecordingUrl"])
        if recording_url:
            return str(recording_url)
    return ""


def fetch_call_details(call_id: str) -> dict[str, Any]:
    api_key = get_setting("VAPI_API_KEY")
    if not api_key:
        raise ValueError("VAPI_API_KEY is missing. Add it to .env.")

    request = urllib.request.Request(
        VAPI_CALL_DETAIL_URL.format(call_id=call_id),
        method="GET",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
            "User-Agent": "bfsi-personal-loan-agent/1.0",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"Vapi fetch failed with HTTP {exc.code}: {error_body}") from exc


def save_call_details(call: dict[str, Any]) -> dict[str, Any]:
    call_id = call.get("id")
    if not call_id:
        raise ValueError("Vapi call details did not include id.")

    customer = call.get("customer") if isinstance(call.get("customer"), dict) else {}
    transcript = mask_sensitive_text(_extract_transcript(call))
    summary = mask_sensitive_text(str(call.get("summary") or ""))
    nlu_text = transcript or summary
    nlu = analyze(nlu_text) if nlu_text else None

    return upsert_call(
        {
            "id": call_id,
            "product": "Personal Loan",
            "timestamp": call.get("startedAt") or call.get("createdAt") or "",
            "status": _status_from_call(call),
            "customer": customer.get("name") or call.get("customerName") or "",
            "phone": customer.get("number") or call.get("customerNumber") or "",
            "duration": call.get("duration") or 0,
            "outcome": nlu.intent if nlu else (call.get("status") or "in_progress"),
            "confidence": nlu.confidence if nlu else 0,
            "transcript": transcript,
            "summary": summary,
            "recording_url": _extract_recording_url(call),
            "ended_reason": call.get("endedReason") or "",
            "vapi_details": call,
        }
    )


def refresh_call(call_id: str) -> dict[str, Any]:
    return save_call_details(fetch_call_details(call_id))


def refresh_all_calls() -> list[dict[str, Any]]:
    refreshed = []
    for record in list_calls():
        call_id = record.get("id")
        if not call_id:
            continue
        try:
            refreshed.append(refresh_call(str(call_id)))
        except Exception as exc:
            record["refresh_error"] = str(exc)
            refreshed.append(record)
    return refreshed


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch Vapi call details and save transcript/recording to dashboard data.")
    parser.add_argument("call_id")
    args = parser.parse_args()
    print(json.dumps(refresh_call(args.call_id), indent=2))


if __name__ == "__main__":
    main()
