"""Parsers for the live MQTT messages of Zendure devices. Pure functions, no network.

The connection and the subscriptions live in mqtt_live.py.
"""

from __future__ import annotations

import json
from typing import Any

REPORT_SUFFIX = "/properties/report"
ENERGY_SUFFIX = "/properties/energy"


def parse_report(payload: bytes | str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Return (properties, circuits) from a property message. Raises ValueError otherwise."""
    try:
        data = json.loads(payload)
    except (TypeError, ValueError) as err:
        raise ValueError("payload is not JSON") from err
    if not isinstance(data, dict):
        raise ValueError("payload is not an object")
    raw_properties = data.get("properties") or {}
    if not isinstance(raw_properties, dict):
        raise ValueError("properties is not an object")
    properties = dict(raw_properties)
    pack_data = data.get("packData")
    if isinstance(pack_data, list):
        properties["packData"] = pack_data
    try:
        entries = list(data.get("circuits") or [])
    except TypeError as err:
        raise ValueError("circuits is not a list") from err
    circuits = [c for c in entries if isinstance(c, dict)]
    if not isinstance(properties, dict):
        raise ValueError("properties is not an object")
    return properties, circuits


def is_report_topic(topic: str) -> bool:
    return topic.endswith("/report") or topic.endswith("/read/reply")
