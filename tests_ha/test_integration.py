"""Integration tests: config flow, setup, entities, devices, reauth, reconfigure, diagnostics.

The Zendure cloud is replaced by a fake with the same async interface as ZendureApi.
"""

import asyncio
import json
import pathlib
from unittest.mock import patch

import pytest
from homeassistant import config_entries
from homeassistant.const import STATE_UNAVAILABLE, EntityCategory
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.zendure_cloud import async_migrate_entry
from custom_components.zendure_cloud import coordinator as coordinator_module
from custom_components.zendure_cloud.client import (
    ApiError,
    AuthError,
    DeviceRef,
    Session,
    parse_spki_base64,
)
from custom_components.zendure_cloud.const import (
    APP_PUBLIC_KEY_B64,
    CONF_ACCOUNT,
    CONF_APP_KEY,
    CONF_PASSWORD,
    CONF_POLL_INTERVAL_S,
    DOMAIN,
)
from custom_components.zendure_cloud.coordinator import DETAIL_MAX_AGE_S
from custom_components.zendure_cloud.diagnostics import async_get_config_entry_diagnostics
from custom_components.zendure_cloud.sensor import SENSORS
from tests.test_crypto import E, N, build_spki_base64

FIXTURE = pathlib.Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "snapshot.json"
APP_KEY_TEXT = build_spki_base64(N, E)
METER_DETAIL = json.loads(FIXTURE.read_text(encoding="utf-8"))["meter_detail"]
SF_DETAIL = json.loads(FIXTURE.read_text(encoding="utf-8"))["solarflow_detail"]
GOOD_PASSWORD = "correct-password"
ACCOUNT = "user@example.invalid"
CONFIG = {CONF_ACCOUNT: ACCOUNT, CONF_PASSWORD: GOOD_PASSWORD}
BUNDLED_KEY_CONFIG = {**CONFIG, CONF_APP_KEY: APP_PUBLIC_KEY_B64}
LEGACY_CONFIG = {**CONFIG, CONF_APP_KEY: APP_KEY_TEXT}


class FakeApi:
    """Same async interface as ZendureApi, no network."""

    accepted_password = GOOD_PASSWORD
    user_id = "user-1"
    fail_solarflow = False
    last_key = None

    def __init__(self, session, key, base_url=None, timeout_s=None):
        self._key = key
        FakeApi.last_key = key

    async def login(self, account, password):
        if password != FakeApi.accepted_password:
            raise AuthError(401, "session not accepted")
        return Session(
            token="fake-token",
            base_url="https://fake.invalid/v2/",
            user_id=self.user_id,
        )

    async def list_devices(self):
        return [DeviceRef(1, 25, "D", "pk1", "dk1", ""), DeviceRef(2, 22, "O", "pk2", "dk2", "")]

    async def meter_detail(self, device):
        return METER_DETAIL

    async def solarflow_detail(self, device):
        if FakeApi.fail_solarflow:
            raise ApiError(500, "server")
        return SF_DETAIL

    async def hems_system_details(self):
        return []


def _patch_api(api_cls=FakeApi):
    return _Both(api_cls)


class _Both:
    def __init__(self, api_cls):
        self._patches = [
            patch("custom_components.zendure_cloud.config_flow.ZendureApi", api_cls),
            patch("custom_components.zendure_cloud.coordinator.ZendureApi", api_cls),
        ]

    def __enter__(self):
        for p in self._patches:
            p.start()
        return self

    def __exit__(self, *exc):
        for p in self._patches:
            p.stop()
        return False


async def _setup_entry(hass, data=CONFIG, unique_id="user-1") -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data=data, unique_id=unique_id)
    entry.add_to_hass(hass)
    with _patch_api():
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


async def test_user_flow_creates_entry_without_storing_an_app_key(hass, enable_custom_integrations):
    with _patch_api():
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        assert result["type"] == "form"
        assert CONF_APP_KEY not in {key.schema for key in result["data_schema"].schema}
        result = await hass.config_entries.flow.async_configure(result["flow_id"], CONFIG)
    assert result["type"] == "create_entry"
    assert result["data"] == CONFIG
    assert result["title"] == ACCOUNT
    assert FakeApi.last_key == parse_spki_base64(APP_PUBLIC_KEY_B64)


async def test_bundled_app_key_is_a_valid_spki_key():
    assert parse_spki_base64(APP_PUBLIC_KEY_B64).size >= 128


async def test_user_flow_aborts_when_devices_belong_to_another_entry(
    hass, enable_custom_integrations
):
    other = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="other-user")
    other.add_to_hass(hass)
    dr.async_get(hass).async_get_or_create(
        config_entry_id=other.entry_id, identifiers={(DOMAIN, "1")}, name="Smart Meter D0"
    )
    with _patch_api():
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_ACCOUNT: ACCOUNT, CONF_PASSWORD: GOOD_PASSWORD}
        )
    assert result["type"] == "abort"
    assert result["reason"] == "device_already_configured"


async def test_user_flow_wrong_password_shows_error(hass, enable_custom_integrations):
    with _patch_api():
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {**CONFIG, CONF_PASSWORD: "wrong"}
        )
    assert result["type"] == "form"
    assert result["errors"] == {"base": "invalid_auth"}


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        (CONFIG, CONFIG),
        (BUNDLED_KEY_CONFIG, CONFIG),
        (LEGACY_CONFIG, LEGACY_CONFIG),
    ],
    ids=["no-key", "duplicate-bundled-key", "custom-legacy-key"],
)
async def test_v1_migration_preserves_entry_and_keeps_only_custom_legacy_keys(hass, data, expected):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=data,
        options={CONF_POLL_INTERVAL_S: 30},
        unique_id="user-1",
        version=1,
    )
    entry.add_to_hass(hass)

    assert await async_migrate_entry(hass, entry)
    assert entry.version == 2
    assert entry.unique_id == "user-1"
    assert entry.data == expected
    assert entry.options == {CONF_POLL_INTERVAL_S: 30}


async def test_version2_migration_is_a_noop(hass):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=LEGACY_CONFIG,
        options={CONF_POLL_INTERVAL_S: 30},
        unique_id="user-1",
        version=2,
    )
    entry.add_to_hass(hass)

    assert await async_migrate_entry(hass, entry)
    assert entry.version == 2
    assert entry.data == LEGACY_CONFIG
    assert entry.options == {CONF_POLL_INTERVAL_S: 30}


async def test_future_entry_version_is_not_migrated(hass):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=CONFIG,
        unique_id="user-1",
        version=99,
    )
    entry.add_to_hass(hass)

    assert not await async_migrate_entry(hass, entry)
    assert entry.version == 99
    assert entry.data == CONFIG


async def test_migrated_entry_uses_bundled_key(hass, enable_custom_integrations):
    entry = MockConfigEntry(domain=DOMAIN, data=BUNDLED_KEY_CONFIG, unique_id="user-1", version=1)
    entry.add_to_hass(hass)
    with _patch_api():
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    assert entry.version == 2
    assert CONF_APP_KEY not in entry.data
    assert entry.runtime_data._key == parse_spki_base64(APP_PUBLIC_KEY_B64)


async def test_migrated_custom_key_is_preserved_for_compatibility(hass, enable_custom_integrations):
    entry = MockConfigEntry(domain=DOMAIN, data=LEGACY_CONFIG, unique_id="user-1", version=1)
    entry.add_to_hass(hass)
    with _patch_api():
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    assert entry.version == 2
    assert entry.data[CONF_APP_KEY] == APP_KEY_TEXT
    assert entry.runtime_data._key == parse_spki_base64(APP_KEY_TEXT)


async def test_user_flow_network_error_shows_cannot_connect(hass, enable_custom_integrations):
    class Unreachable(FakeApi):
        async def login(self, account, password):
            raise ApiError(None, "network error")

    with _patch_api(Unreachable):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        result = await hass.config_entries.flow.async_configure(result["flow_id"], CONFIG)
    assert result["errors"] == {"base": "cannot_connect"}


async def test_user_flow_times_out_instead_of_hanging(hass, enable_custom_integrations):
    class Hanging(FakeApi):
        async def login(self, account, password):
            await asyncio.sleep(10)
            return await super().login(account, password)

    with (
        _patch_api(Hanging),
        patch("custom_components.zendure_cloud.config_flow.VALIDATE_TIMEOUT_S", 0.1),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        result = await hass.config_entries.flow.async_configure(result["flow_id"], CONFIG)
    assert result["type"] == "form"
    assert result["errors"] == {"base": "cannot_connect"}


async def test_user_flow_without_devices_shows_error(hass, enable_custom_integrations):
    class NoDevices(FakeApi):
        async def list_devices(self):
            return []

    with _patch_api(NoDevices):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        result = await hass.config_entries.flow.async_configure(result["flow_id"], CONFIG)
    assert result["errors"] == {"base": "no_devices"}


async def test_setup_creates_entities_with_values(hass, enable_custom_integrations):
    await _setup_entry(hass)
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, "1_meter_power_w")
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None and float(state.state) == 177.0
    assert state.attributes["evidence_status"] == "derived"
    soc = registry.async_get_entity_id("sensor", DOMAIN, "2_sf_soc_percent")
    assert float(hass.states.get(soc).state) == 10.0


async def test_verified_home_output_keeps_its_unique_id(hass, enable_custom_integrations):
    assert next(d for d in SENSORS if d.key == "sf_home_power_w").status_default == "verified"
    await _setup_entry(hass)
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, "2_sf_home_power_w")
    assert entity_id is not None
    assert registry.async_get(entity_id).disabled_by is None
    state = hass.states.get(entity_id)
    assert state is not None
    assert float(state.state) == SF_DETAIL["outputHomePower"]
    assert state.attributes["evidence_status"] == "verified"


async def test_devices_are_registered_with_model(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)
    devices = dr.async_get(hass)
    meter = devices.async_get_device_by_identifier((DOMAIN, "1"), entry.entry_id)
    solar = devices.async_get_device_by_identifier((DOMAIN, "2"), entry.entry_id)
    assert meter is not None and meter.model == "Smart Meter D0"
    assert solar is not None and solar.model == "SolarFlow 800 Pro2"


async def test_hypothesis_entities_are_disabled_and_diagnostic(hass, enable_custom_integrations):
    await _setup_entry(hass)
    registry = er.async_get(hass)
    hypothesis = registry.async_get_entity_id("sensor", DOMAIN, "2_sf_battery_power_w")
    assert hypothesis is not None
    entry = registry.async_get(hypothesis)
    assert entry.disabled_by is not None
    assert entry.entity_category is EntityCategory.DIAGNOSTIC


async def test_verified_pv_power_is_enabled_by_default(hass, enable_custom_integrations):
    assert next(d for d in SENSORS if d.key == "sf_pv_power_w").status_default == "verified"
    await _setup_entry(hass)
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, "2_sf_pv_power_w")
    assert entity_id is not None
    assert registry.async_get(entity_id).disabled_by is None
    state = hass.states.get(entity_id)
    assert state is not None
    assert float(state.state) == SF_DETAIL["solarInputPower"]
    assert state.attributes["evidence_status"] == "verified"


@pytest.mark.parametrize("key", ["sf_pv_power_w", "sf_grid_input_w"])
@pytest.mark.parametrize(
    "disabled_by", [None, er.RegistryEntryDisabler.INTEGRATION, er.RegistryEntryDisabler.USER]
)
async def test_existing_sensor_registry_state_is_preserved(
    hass, enable_custom_integrations, key, disabled_by
):
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    registry = er.async_get(hass)
    existing = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"2_{key}",
        config_entry=entry,
        suggested_object_id=f"legacy_{key}_unbestatigt",
        disabled_by=disabled_by,
    )
    with _patch_api():
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"2_{key}")
    assert entity_id == existing.entity_id
    assert registry.async_get(entity_id).disabled_by == disabled_by
    assert (hass.states.get(entity_id) is None) == (disabled_by is not None)


async def test_derived_grid_input_is_enabled_by_default(hass, enable_custom_integrations):
    assert next(d for d in SENSORS if d.key == "sf_grid_input_w").status_default == "derived"
    await _setup_entry(hass)
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, "2_sf_grid_input_w")
    assert entity_id is not None
    assert registry.async_get(entity_id).disabled_by is None
    state = hass.states.get(entity_id)
    assert state is not None
    assert float(state.state) == SF_DETAIL["gridInputPower"]
    assert state.attributes["evidence_status"] == "derived"


async def test_verified_pv_channels_are_enabled_by_default(hass, enable_custom_integrations):
    await _setup_entry(hass)
    registry = er.async_get(hass)
    for key in ("sf_pv1_power_w", "sf_pv2_power_w", "sf_pv3_power_w", "sf_pv4_power_w"):
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"2_{key}")
        assert entity_id is not None, key
        assert registry.async_get(entity_id).disabled_by is None, key


async def test_rejected_login_starts_reauth(hass, enable_custom_integrations):
    entry = MockConfigEntry(
        domain=DOMAIN, data={**CONFIG, CONF_PASSWORD: "stale"}, unique_id="user-1"
    )
    entry.add_to_hass(hass)
    with _patch_api():
        await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    assert entry.state is config_entries.ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert any(flow["context"]["source"] == config_entries.SOURCE_REAUTH for flow in flows)


async def test_reauth_with_new_password_reloads_entry(hass, enable_custom_integrations):
    entry = MockConfigEntry(
        domain=DOMAIN, data={**CONFIG, CONF_PASSWORD: "stale"}, unique_id="user-1"
    )
    entry.add_to_hass(hass)
    with _patch_api():
        await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        flow = next(
            f
            for f in hass.config_entries.flow.async_progress_by_handler(DOMAIN)
            if f["context"]["source"] == config_entries.SOURCE_REAUTH
        )
        result = await hass.config_entries.flow.async_configure(
            flow["flow_id"], {CONF_PASSWORD: GOOD_PASSWORD}
        )
        await hass.async_block_till_done()
    assert result["type"] == "abort"
    assert result["reason"] == "reauth_successful"
    assert entry.data[CONF_PASSWORD] == GOOD_PASSWORD
    assert entry.state is config_entries.ConfigEntryState.LOADED


async def test_reauth_with_other_account_is_refused(hass, enable_custom_integrations):
    entry = MockConfigEntry(
        domain=DOMAIN, data={**CONFIG, CONF_PASSWORD: "stale"}, unique_id="user-0"
    )
    entry.add_to_hass(hass)
    with _patch_api():
        await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        flow = next(
            f
            for f in hass.config_entries.flow.async_progress_by_handler(DOMAIN)
            if f["context"]["source"] == config_entries.SOURCE_REAUTH
        )
        result = await hass.config_entries.flow.async_configure(
            flow["flow_id"], {CONF_PASSWORD: GOOD_PASSWORD}
        )
    assert result["type"] == "abort"
    assert result["reason"] == "wrong_account"


async def test_reconfigure_updates_entry(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)
    with _patch_api():
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": config_entries.SOURCE_RECONFIGURE, "entry_id": entry.entry_id},
        )
        assert result["type"] == "form"
        assert CONF_APP_KEY not in {key.schema for key in result["data_schema"].schema}
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_ACCOUNT: ACCOUNT, CONF_PASSWORD: GOOD_PASSWORD}
        )
        await hass.async_block_till_done()
    assert result["type"] == "abort"
    assert result["reason"] == "reconfigure_successful"
    assert CONF_APP_KEY not in entry.data


async def test_reconfigure_refuses_another_account(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)

    class OtherAccount(FakeApi):
        user_id = "other-user"

    with _patch_api(OtherAccount):
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": config_entries.SOURCE_RECONFIGURE, "entry_id": entry.entry_id},
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_ACCOUNT: ACCOUNT, CONF_PASSWORD: GOOD_PASSWORD}
        )
        await hass.async_block_till_done()

    assert result["type"] == "abort"
    assert result["reason"] == "wrong_account"


async def test_reconfigure_rejects_invalid_legacy_app_key(hass, enable_custom_integrations):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={**CONFIG, CONF_APP_KEY: "not-base64"},
        unique_id="user-1",
    )
    entry.add_to_hass(hass)

    with _patch_api():
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": config_entries.SOURCE_RECONFIGURE, "entry_id": entry.entry_id},
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_ACCOUNT: ACCOUNT, CONF_PASSWORD: GOOD_PASSWORD}
        )

    assert result["type"] == "form"
    assert result["errors"] == {"base": "invalid_key"}


@pytest.mark.parametrize("missing_user_id", [None, ""])
async def test_reconfigure_unknown_error_for_missing_session_user_id(
    hass, enable_custom_integrations, missing_user_id
):
    entry = await _setup_entry(hass)

    class MissingUserId(FakeApi):
        async def login(self, account, password):
            session = await super().login(account, password)
            return Session(
                token=session.token,
                base_url=session.base_url,
                user_id=missing_user_id,
            )

    with _patch_api(MissingUserId):
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": config_entries.SOURCE_RECONFIGURE, "entry_id": entry.entry_id},
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_ACCOUNT: ACCOUNT, CONF_PASSWORD: GOOD_PASSWORD}
        )

    assert result["type"] == "form"
    assert result["errors"] == {"base": "unknown"}


async def test_reconfigure_unknown_error_for_api_error_code(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)

    class CodedApiError(FakeApi):
        async def login(self, account, password):
            raise ApiError(418, "synthetic api error")

    with _patch_api(CodedApiError):
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": config_entries.SOURCE_RECONFIGURE, "entry_id": entry.entry_id},
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_ACCOUNT: ACCOUNT, CONF_PASSWORD: GOOD_PASSWORD}
        )

    assert result["type"] == "form"
    assert result["errors"] == {"base": "unknown"}


async def test_failing_device_keeps_last_values_of_all_devices(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)
    registry = er.async_get(hass)
    soc = registry.async_get_entity_id("sensor", DOMAIN, "2_sf_soc_percent")
    assert float(hass.states.get(soc).state) == 10.0
    FakeApi.fail_solarflow = True
    try:
        with _patch_api():
            await entry.runtime_data.async_refresh()
            await hass.async_block_till_done()
    finally:
        FakeApi.fail_solarflow = False
    assert entry.runtime_data.last_update_success
    assert float(hass.states.get(soc).state) == 10.0
    assert (
        float(
            hass.states.get(registry.async_get_entity_id("sensor", DOMAIN, "1_meter_power_w")).state
        )
        == 177.0
    )


async def test_held_values_of_a_failing_device_expire_after_the_age_limit(
    hass, enable_custom_integrations
):
    clock = [1000.0]
    with patch.object(coordinator_module, "monotonic", lambda: clock[0]):
        entry = await _setup_entry(hass)
        registry = er.async_get(hass)
        soc = registry.async_get_entity_id("sensor", DOMAIN, "2_sf_soc_percent")
        FakeApi.fail_solarflow = True
        try:
            clock[0] = 1000.0 + DETAIL_MAX_AGE_S
            with _patch_api():
                await entry.runtime_data.async_refresh()
                await hass.async_block_till_done()
            assert float(hass.states.get(soc).state) == 10.0
            clock[0] = 1000.0 + DETAIL_MAX_AGE_S + 1
            with _patch_api():
                await entry.runtime_data.async_refresh()
                await hass.async_block_till_done()
        finally:
            FakeApi.fail_solarflow = False
    assert hass.states.get(soc).state == STATE_UNAVAILABLE


async def test_diagnostics_hide_credentials(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)
    hass.config_entries.async_update_entry(
        entry,
        data={
            **entry.data,
            CONF_APP_KEY: APP_KEY_TEXT,
            "accessToken": "synthetic-access-token",
            "iotPassword": "synthetic-iot-password",
            "iotUserName": "synthetic-iot-user",
            "deviceKey": "synthetic-device-key",
            "serialNumber": "synthetic-serial",
        },
    )
    diagnostics = await async_get_config_entry_diagnostics(hass, entry)
    dumped = json.dumps(diagnostics)
    assert GOOD_PASSWORD not in dumped
    assert ACCOUNT not in dumped
    assert APP_KEY_TEXT not in dumped
    for secret in (
        "synthetic-access-token",
        "synthetic-iot-password",
        "synthetic-iot-user",
        "synthetic-device-key",
        "synthetic-serial",
    ):
        assert secret not in dumped
    assert diagnostics["devices"]["device_1"]["model"] == "Smart Meter D0"
    assert diagnostics["devices"]["device_1"]["values"]["meter_power_w"]["value"] == 177.0


EXPECTED_UNIQUE_IDS = sorted(
    [
        "1_meter_energy_today_kwh",
        "1_meter_energy_total_kwh",
        "1_meter_export_today_kwh",
        "1_meter_export_total_kwh",
        "1_meter_phase1_w",
        "1_meter_phase2_w",
        "1_meter_phase3_w",
        "1_meter_power_w",
        "2_sf_ac_output_power_w",
        "2_sf_battery_firmware",
        "2_sf_battery_power_w",
        "2_sf_cell_max_voltage_v",
        "2_sf_cell_min_voltage_v",
        "2_sf_charge_available_w",
        "2_sf_charge_power_w",
        "2_sf_dc_output_power_w",
        "2_sf_discharge_available_w",
        "2_sf_fault_level",
        "2_sf_grid_input_w",
        "2_sf_grid_state",
        "2_sf_home_power_w",
        "2_sf_inverse_max_power_w",
        "2_sf_inverter_output_power_w",
        "2_sf_off_grid_w",
        "2_sf_output_limit_w",
        "2_sf_output_power_w",
        "2_sf_pack_charge_total_kwh",
        "2_sf_pack_discharge_total_kwh",
        "2_sf_pack_input_power_w",
        "2_sf_pack_output_power_w",
        "2_sf_pack_state",
        "2_sf_pack_temperature_c",
        "2_sf_pack_voltage_v",
        "2_sf_pv1_power_w",
        "2_sf_pv2_power_w",
        "2_sf_pv3_power_w",
        "2_sf_pv4_power_w",
        "2_sf_pv_num",
        "2_sf_pv_power_w",
        "2_sf_pv_total_kwh",
        "2_sf_pack_num",
        "2_sf_remaining_input_min",
        "2_sf_remaining_output_min",
        "2_sf_pack1_soc_percent",
        "2_sf_pack1_power_w",
        "2_sf_pack1_current_a",
        "2_sf_pack1_state",
        "2_sf_pack1_heat_state",
        "2_sf_soc_min_percent",
        "2_sf_soc_percent",
        "2_sf_soc_set_percent",
        "2_sf_today_energy_kwh",
    ]
)


async def test_setup_keeps_every_entity_and_unique_id(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)
    entries = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    # 45 static sensor entities, two restored HTTPS power hypotheses, and five pack readings.
    assert len(entries) == 52
    assert sorted(e.unique_id for e in entries) == EXPECTED_UNIQUE_IDS
    assert {e.domain for e in entries} == {"sensor"}
    assert not hasattr(entry.runtime_data, "_live_feed")
    assert not hasattr(entry.runtime_data, "_mqtt_credentials")
    assert not hasattr(entry.runtime_data, "mqtt_tls")


async def test_rejected_sign_in_during_polling_starts_reauth(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)

    async def rejected(self, device):
        raise AuthError(401, "session not accepted")

    with patch.object(FakeApi, "solarflow_detail", rejected):
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
    assert not entry.runtime_data.last_update_success
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert any(flow["context"]["source"] == config_entries.SOURCE_REAUTH for flow in flows)


@pytest.mark.parametrize("error", [AttributeError, IndexError, KeyError, TypeError, ValueError])
async def test_unexpected_structure_of_one_device_keeps_the_others_updating(
    hass, enable_custom_integrations, caplog, error
):
    entry = await _setup_entry(hass)
    registry = er.async_get(hass)
    meter_power = registry.async_get_entity_id("sensor", DOMAIN, "1_meter_power_w")
    soc = registry.async_get_entity_id("sensor", DOMAIN, "2_sf_soc_percent")

    def broken_mapper(detail):
        raise error("unexpected structure")

    async def changed_meter(self, device):
        return {**METER_DETAIL, "totalPower": 250}

    with (
        patch.object(FakeApi, "meter_detail", changed_meter),
        patch.object(coordinator_module, "map_solarflow", broken_mapper),
    ):
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
    assert entry.runtime_data.last_update_success
    assert float(hass.states.get(meter_power).state) == 250.0
    assert float(hass.states.get(soc).state) == 10.0
    assert f"({error.__name__})" in caplog.text
