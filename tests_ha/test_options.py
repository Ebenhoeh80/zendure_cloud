"""Options flow: the cloud poll interval. Default 60 s, saved values reload the entry.

The Zendure cloud is replaced by a fake with the same async interface as ZendureApi.
"""

import json
import pathlib
from datetime import timedelta
from unittest.mock import patch

import pytest
from homeassistant import config_entries
from homeassistant.data_entry_flow import InvalidData
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.zendure_cloud.client import DeviceRef, Session
from custom_components.zendure_cloud.const import (
    CONF_ACCOUNT,
    CONF_MQTT_TLS,
    CONF_PASSWORD,
    CONF_POLL_INTERVAL_S,
    DOMAIN,
)

FIXTURE = pathlib.Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "snapshot.json"
METER_DETAIL = json.loads(FIXTURE.read_text(encoding="utf-8"))["meter_detail"]
SF_DETAIL = json.loads(FIXTURE.read_text(encoding="utf-8"))["solarflow_detail"]
CONFIG = {
    CONF_ACCOUNT: "user@example.invalid",
    CONF_PASSWORD: "correct-password",
}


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
        return METER_DETAIL

    async def solarflow_detail(self, device):
        return SF_DETAIL


async def _setup_entry(hass) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


async def test_default_poll_interval_is_60_seconds(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)
    assert entry.runtime_data.update_interval == timedelta(seconds=60)


async def test_options_form_defaults_to_60_seconds(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    assert flow["type"] == "form"
    assert flow["step_id"] == "init"
    key = next(k for k in flow["data_schema"].schema if k == CONF_POLL_INTERVAL_S)
    assert key.default() == 60


async def test_saved_interval_reloads_entry_with_new_interval(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)
    with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
        flow = await hass.config_entries.options.async_init(entry.entry_id)
        result = await hass.config_entries.options.async_configure(
            flow["flow_id"], {CONF_POLL_INTERVAL_S: 30}
        )
        await hass.async_block_till_done()
    assert result["type"] == "create_entry"
    assert entry.options == {CONF_POLL_INTERVAL_S: 30, CONF_MQTT_TLS: False}
    assert entry.state is config_entries.ConfigEntryState.LOADED
    assert entry.runtime_data.update_interval == timedelta(seconds=30)


@pytest.mark.parametrize("value", [5, 600])
async def test_out_of_range_interval_is_refused(hass, enable_custom_integrations, value):
    entry = await _setup_entry(hass)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    with pytest.raises(InvalidData) as err:
        await hass.config_entries.options.async_configure(
            flow["flow_id"], {CONF_POLL_INTERVAL_S: value}
        )
    assert CONF_POLL_INTERVAL_S in err.value.schema_errors
    assert entry.options == {}
    assert entry.runtime_data.update_interval == timedelta(seconds=60)


async def test_mqtt_tls_option_is_saved_and_reload_restarts_entry(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)
    with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
        flow = await hass.config_entries.options.async_init(entry.entry_id)
        result = await hass.config_entries.options.async_configure(
            flow["flow_id"],
            {CONF_POLL_INTERVAL_S: 60, CONF_MQTT_TLS: True},
        )
        await hass.async_block_till_done()
    assert result["type"] == "create_entry"
    assert entry.options == {CONF_POLL_INTERVAL_S: 60, CONF_MQTT_TLS: True}
    assert entry.state is config_entries.ConfigEntryState.LOADED


async def test_interval_change_keeps_every_entity(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)
    registry = er.async_get(hass)
    before = er.async_entries_for_config_entry(registry, entry.entry_id)
    with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
        flow = await hass.config_entries.options.async_init(entry.entry_id)
        await hass.config_entries.options.async_configure(
            flow["flow_id"], {CONF_POLL_INTERVAL_S: 30}
        )
        await hass.async_block_till_done()
    after = er.async_entries_for_config_entry(registry, entry.entry_id)
    assert len(before) == 51
    assert len(after) == len(before)
    assert sorted(e.unique_id for e in after) == sorted(e.unique_id for e in before)
