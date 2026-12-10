"""Integration tests: config flow, setup, entities, reauth. The Zendure cloud is replaced by a fake."""

import json
import pathlib
import time
from unittest.mock import patch

from homeassistant import config_entries
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.zendure_cloud.client import AuthError, DeviceRef, Session
from custom_components.zendure_cloud.const import CONF_ACCOUNT, CONF_APP_KEY, CONF_PASSWORD, DOMAIN
from tests.test_crypto import E, N, build_spki_base64

FIXTURE = pathlib.Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "snapshot.json"
APP_KEY_TEXT = build_spki_base64(N, E)
METER_DETAIL = json.loads(FIXTURE.read_text(encoding="utf-8"))["meter_detail"]
SF_DETAIL = json.loads(FIXTURE.read_text(encoding="utf-8"))["solarflow_detail"]
GOOD_PASSWORD = "correct-password"
CONFIG = {CONF_ACCOUNT: "user@example.invalid", CONF_PASSWORD: GOOD_PASSWORD, CONF_APP_KEY: APP_KEY_TEXT}


class FakeApi:
    """Stands in for ZendureApi: no network, same method names and return types."""

    accepted_password = GOOD_PASSWORD

    def __init__(self, key, base_url=None):
        self._key = key

    def login(self, account, password):
        if password != FakeApi.accepted_password:
            raise AuthError(401, "session not accepted")
        return Session(token="fake-token", base_url="https://fake.invalid/v2/", user_id="user-1",
                       iot_url="", iot_user="", iot_password_enc="")

    def list_devices(self):
        return [DeviceRef(1, 25, "D", "pk1", "dk1", "meter"), DeviceRef(2, 22, "O", "pk2", "dk2", "sf")]

    def meter_detail(self, device):
        return METER_DETAIL

    def solarflow_detail(self, device):
        return SF_DETAIL


async def test_user_flow_creates_entry(hass, enable_custom_integrations):
    with patch("custom_components.zendure_cloud.config_flow.ZendureApi", FakeApi):
        result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
        assert result["type"] == "form"
        result = await hass.config_entries.flow.async_configure(result["flow_id"], CONFIG)
    assert result["type"] == "create_entry"
    assert result["data"][CONF_ACCOUNT] == CONFIG[CONF_ACCOUNT]


async def test_user_flow_wrong_password_shows_error(hass, enable_custom_integrations):
    with patch("custom_components.zendure_cloud.config_flow.ZendureApi", FakeApi):
        result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
        bad = {**CONFIG, CONF_PASSWORD: "wrong"}
        result = await hass.config_entries.flow.async_configure(result["flow_id"], bad)
    assert result["type"] == "form"
    assert result["errors"] == {"base": "invalid_auth"}


async def test_user_flow_invalid_key_shows_error(hass, enable_custom_integrations):
    with patch("custom_components.zendure_cloud.config_flow.ZendureApi", FakeApi):
        result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
        bad = {**CONFIG, CONF_APP_KEY: "not-base64!!"}
        result = await hass.config_entries.flow.async_configure(result["flow_id"], bad)
    assert result["errors"] == {"base": "invalid_key"}


async def test_user_flow_times_out_instead_of_hanging(hass, enable_custom_integrations):
    class HangingApi(FakeApi):
        def login(self, account, password):
            time.sleep(0.5)
            return super().login(account, password)

    with patch("custom_components.zendure_cloud.config_flow.ZendureApi", HangingApi), patch(
        "custom_components.zendure_cloud.config_flow.VALIDATE_TIMEOUT_S", 0.1
    ):
        result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
        result = await hass.config_entries.flow.async_configure(result["flow_id"], CONFIG)
    assert result["type"] == "form"
    assert result["errors"] == {"base": "cannot_connect"}


async def test_setup_creates_entities_with_values(hass, enable_custom_integrations):
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_1_meter_power_w")
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None and float(state.state) == 177.0
    assert state.attributes["evidence_status"] == "verified"
    soc = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_2_sf_soc_percent")
    assert float(hass.states.get(soc).state) == 10.0


async def test_hypothesis_entities_are_disabled_by_default(hass, enable_custom_integrations):
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    registry = er.async_get(hass)
    pv = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_2_sf_pv_power_w")
    assert pv is not None
    assert registry.async_get(pv).disabled_by is not None


async def test_rejected_login_starts_reauth(hass, enable_custom_integrations):
    entry = MockConfigEntry(domain=DOMAIN, data={**CONFIG, CONF_PASSWORD: "stale"}, unique_id="user-1")
    entry.add_to_hass(hass)
    with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
        await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    assert entry.state is config_entries.ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert any(flow["context"]["source"] == config_entries.SOURCE_REAUTH for flow in flows)
