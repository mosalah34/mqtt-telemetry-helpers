"""JSON payload with a version, timestamp and numeric value."""
from __future__ import annotations

import json
import math


class PayloadError(ValueError):
    pass


def encode(value: float, ts: float, unit: str = "") -> bytes:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise PayloadError("value must be a finite number")
    return json.dumps({"v": 1, "ts": ts, "value": value, "unit": unit},
                      separators=(",", ":")).encode()


def decode(data: bytes) -> dict:
    try:
        obj = json.loads(data)
    except (ValueError, UnicodeDecodeError) as exc:
        raise PayloadError("not valid JSON") from exc
    if not isinstance(obj, dict) or obj.get("v") != 1:
        raise PayloadError("unsupported payload version")
    val = obj.get("value")
    if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
        raise PayloadError("missing or non-numeric value")
    if not isinstance(obj.get("ts"), (int, float)):
        raise PayloadError("missing timestamp")
    return {"ts": obj["ts"], "value": val, "unit": obj.get("unit", "")}
