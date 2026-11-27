"""Topic convention: <site>/<device>/<kind>/<metric>, e.g. farm1/esp32-01/telemetry/temperature."""
from __future__ import annotations

import re

_PART = re.compile(r"^[A-Za-z0-9_\-]+$")
KINDS = ("telemetry", "status", "cmd")


def build_topic(site: str, device: str, kind: str, metric: str) -> str:
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}")
    for p in (site, device, metric):
        if not _PART.match(p):
            raise ValueError(f"invalid topic part: {p!r}")
    return f"{site}/{device}/{kind}/{metric}"


def parse_topic(topic: str) -> dict:
    parts = topic.split("/")
    if len(parts) != 4 or parts[2] not in KINDS or not all(_PART.match(p) for p in parts):
        raise ValueError(f"not a valid topic: {topic!r}")
    return dict(zip(("site", "device", "kind", "metric"), parts))


def topic_matches(pattern: str, topic: str) -> bool:
    """MQTT wildcard match: '+' is one level, '#' is the rest (last level only)."""
    pp, tp = pattern.split("/"), topic.split("/")
    for i, p in enumerate(pp):
        if p == "#":
            return i == len(pp) - 1
        if i >= len(tp):
            return False
        if p != "+" and p != tp[i]:
            return False
    return len(pp) == len(tp)
