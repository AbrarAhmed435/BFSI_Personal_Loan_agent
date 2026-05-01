from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import CALLS_JSON, DATA_DIR
from src.privacy import mask_phone, mask_sensitive_text


def _read_calls(path: Path = CALLS_JSON) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        return []


def _write_calls(calls: list[dict[str, Any]], path: Path = CALLS_JSON) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(calls, indent=2), encoding="utf-8")


def upsert_call(record: dict[str, Any], path: Path = CALLS_JSON) -> dict[str, Any]:
    calls = _read_calls(path)
    call_id = record.get("id") or record.get("conversation_id")
    if not call_id:
        call_id = f"local-{datetime.now(timezone.utc).timestamp()}"
        record["id"] = call_id

    record["updated_at"] = datetime.now(timezone.utc).isoformat()
    if record.get("phone"):
        record["phone_masked"] = mask_phone(record.get("phone"))
    if record.get("transcript"):
        record["transcript"] = mask_sensitive_text(record.get("transcript"))
    if record.get("summary"):
        record["summary"] = mask_sensitive_text(record.get("summary"))

    for idx, existing in enumerate(calls):
        existing_id = existing.get("id") or existing.get("conversation_id")
        if existing_id == call_id:
            merged = {**existing, **record}
            calls[idx] = merged
            _write_calls(calls, path)
            return merged

    calls.insert(0, record)
    _write_calls(calls, path)
    return record


def list_calls(path: Path = CALLS_JSON) -> list[dict[str, Any]]:
    return _read_calls(path)
