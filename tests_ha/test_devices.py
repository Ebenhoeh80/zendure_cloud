"""Device removal: a device can only be removed once the cloud no longer delivers it.

The Zendure cloud is replaced by a fake with the same async interface as ZendureApi.
"""

import base64
import json
import pathlib
from unittest.mock import patch

from homeassistant.helpers import device_registry as dr
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.zendure_cloud import async_remove_config_entry_device
from custom_components.zendure_cloud.client import DeviceRef, Session
from custom_components.zendure_cloud.const import CONF_ACCOUNT, CONF_APP_KEY, CONF_PASSWORD, DOMAIN

FIXTURE = pathlib.Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "snapshot.json"
SNAPSHOT = json.loads(FIXTURE.read_text(encoding="utf-8"))
ACCOUNT = "user@example.invalid"


def _der(tag: int, body: bytes) -> bytes:
    if len(body) < 128:
        return bytes([tag, len(body)]) + body
    raw = len(body).to_bytes((len(body).bit_length() + 7) // 8, "big")
    return bytes([tag, 0x80 | len(raw)]) + raw + body


def _der_int(value: int) -> bytes:
    return _der(0x02, value.to_bytes((value.bit_length() + 8) // 8, "big"))


def _spki_base64(n: int, e: int) -> str:
    rsa_public_key = _der(0x30, _der_int(n) + _der_int(e))
    algorithm = _der(0x30, bytes.fromhex("06092a864886f70d0101010500"))
    bit_string = _der(0x03, b"\x00" + rsa_public_key)
    return base64.b64encode(_der(0x30, algorithm + bit_string)).decode("ascii")


# Structurally valid public key for the parser only; no secret, nothing is decrypted.
APP_KEY_TEXT = _spki_base64((1 << 1023) | 1, 65537)
CONFIG = {CONF_ACCOUNT: ACCOUNT, CONF_PASSWORD: "correct-password", CONF_APP_KEY: APP_KEY_TEXT}


class FakeApi:
    """Same async interface as ZendureApi, no network."""

    def __init__(self, session, key, base_url=None, timeout_s=None):
        self._key = key

    async def login(self, account, password):
        return Session(
            token="fake-token",
            base_url="https://fake.invalid/v2/",
            user_id="user-1",
            iot_url="",
            iot_user="",
            iot_password_enc="",
        )

    async def list_devices(self):
        return [DeviceRef(1, 25, "D", "pk1", "dk1", ""), DeviceRef(2, 22, "O", "pk2", "dk2", "")]

    async def meter_detail(self, device):
        return SNAPSHOT["meter_detail"]

    async def solarflow_detail(self, device):
        return SNAPSHOT["solarflow_detail"]


async def _setup_entry(hass) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


async def test_device_with_active_source_cannot_be_removed(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)
    device = dr.async_get(hass).async_get_device_by_identifier((DOMAIN, "1"), entry.entry_id)
    assert device is not None
    assert await async_remove_config_entry_device(hass, entry, device) is False


async def test_device_without_source_can_be_removed(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)
    stale = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={(DOMAIN, "99")}, name="Former device"
    )
    assert await async_remove_config_entry_device(hass, entry, stale) is True


async def test_device_is_kept_while_the_entry_is_not_loaded(hass, enable_custom_integrations):
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={(DOMAIN, "1")}, name="Smart Meter D0"
    )
    assert await async_remove_config_entry_device(hass, entry, device) is False
