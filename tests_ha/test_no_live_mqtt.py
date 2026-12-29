"""The integration must rely on HTTPS cloud polling only, with no MQTT transport."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTEGRATION = ROOT / "custom_components" / "zendure_cloud"


def test_manifest_uses_cloud_polling_without_mqtt_dependency():
    manifest = json.loads((INTEGRATION / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["iot_class"] == "cloud_polling"
    assert not any(
        "mqtt" in requirement.lower() or "paho" in requirement.lower()
        for requirement in manifest.get("requirements", [])
    )


def test_no_mqtt_transport_or_binary_sensor_modules_remain():
    assert not (INTEGRATION / "client" / "mqtt_live.py").exists()
    assert not (INTEGRATION / "client" / "mqtt_feed.py").exists()
    assert not (INTEGRATION / "binary_sensor.py").exists()
    assert not (INTEGRATION / "certificates").exists()
