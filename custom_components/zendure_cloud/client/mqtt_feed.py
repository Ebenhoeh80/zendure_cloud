"""Live values over the app's MQTT broker (read-only subscription).

parse_report() is pure and does not need a network. The live feed needs the optional
package paho-mqtt and is imported lazily.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any


def parse_report(payload: bytes | str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Return (properties, circuits) from a /report or /read/reply message. Raises ValueError otherwise."""
    try:
        data = json.loads(payload)
    except (TypeError, ValueError) as err:
        raise ValueError("payload is not JSON") from err
    if not isinstance(data, dict):
        raise ValueError("payload is not an object")
    properties = data.get("properties") or {}
    circuits = [c for c in data.get("circuits") or [] if isinstance(c, dict)]
    if not isinstance(properties, dict):
        raise ValueError("properties is not an object")
    return properties, circuits


def is_report_topic(topic: str) -> bool:
    return topic.endswith("/report") or topic.endswith("/read/reply")


class LiveFeed:
    """Subscribes to /{productKey}/{deviceKey}/# and forwards parsed reports to a callback."""

    def __init__(
        self,
        host: str,
        port: int,
        username: str,
        password: str,
        client_id: str,
        topics: list[str],
        on_report: Callable[[dict[str, Any], list[dict[str, Any]]], None],
    ) -> None:
        self._host = host
        self._port = port
        self._username = username
        self._password = password
        self._client_id = client_id
        self._topics = topics
        self._on_report = on_report
        self._client: Any = None

    def start(self) -> None:
        import paho.mqtt.client as mqtt  # optional dependency

        client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2, client_id=self._client_id, protocol=mqtt.MQTTv311
        )
        client.username_pw_set(self._username, self._password)
        client.on_connect = self._on_connect
        client.on_message = self._on_message
        client.connect(self._host, self._port, keepalive=30)
        client.loop_start()
        self._client = client

    def stop(self) -> None:
        if self._client is not None:
            self._client.loop_stop()
            self._client.disconnect()
            self._client = None

    def _on_connect(
        self, client: Any, userdata: Any, flags: Any, reason_code: Any, properties: Any = None
    ) -> None:
        for topic in self._topics:
            client.subscribe(topic)

    def _on_message(self, client: Any, userdata: Any, message: Any) -> None:
        if not is_report_topic(message.topic):
            return
        try:
            props, circuits = parse_report(message.payload)
        except ValueError:
            return
        self._on_report(props, circuits)
