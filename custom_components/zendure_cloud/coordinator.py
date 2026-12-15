"""Polling coordinator: one login session, all detected devices, read-only."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field, replace
from datetime import timedelta
from time import monotonic
from time import time as wall_time
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryError, HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import (
    DERIVED,
    LIVE_ENERGY,
    LIVE_REPORT,
    ApiError,
    AuthError,
    DeviceRef,
    Measurement,
    MqttCredentials,
    ZendureApi,
    ZendureMqttFeed,
    credentials_from_session,
    map_meter,
    map_mqtt_energy,
    map_mqtt_report,
    map_solarflow,
    parse_spki_base64,
)
from .const import (
    APP_PUBLIC_KEY_B64,
    CONF_ACCOUNT,
    CONF_APP_KEY,
    CONF_MQTT_TLS,
    CONF_PASSWORD,
    CONF_POLL_INTERVAL_S,
    DEFAULT_POLL_INTERVAL_S,
    DOMAIN,
    MAX_POLL_INTERVAL_S,
    MIN_POLL_INTERVAL_S,
    MODEL_METER,
    MODEL_SOLARFLOW,
)
from .energy import MAX_GAP_S, PV_CHANNEL_KEYS, EnergyTotals, summed_power_w
from .repairs import async_create_reauth_issue

_LOGGER = logging.getLogger(__name__)

KIND_METER = "meter"
KIND_SOLARFLOW = "solarflow"

# A live MQTT value older than this is no longer shown; the cloud poll supplies the value again.
MQTT_MAX_AGE_S = 120

# After a failed detail request, the last values of a device are kept for this long at most.
DETAIL_MAX_AGE_S = 120

ENERGY_STORE_VERSION = 1
ENERGY_SAVE_DELAY_S = 60

# (sensor key, channel, power measurements it is summed from, status, evidence)
ENERGY_CHANNELS: tuple[tuple[str, str, tuple[str, ...], str, str], ...] = (
    (
        "sf_pack_charge_total_kwh",
        "charge",
        ("sf_pack_output_power_w",),
        DERIVED,
        "integral of the charge power over one-minute samples; estimate, not compared with app",
    ),
    (
        "sf_pack_discharge_total_kwh",
        "discharge",
        ("sf_pack_input_power_w",),
        DERIVED,
        "integral of the discharge power over one-minute samples; estimate, not compared with app",
    ),
    (
        "sf_pv_total_kwh",
        "pv",
        PV_CHANNEL_KEYS,
        DERIVED,
        "sum of the four PV channels (channels 1 and 3 matched the app; 2 and 4 read 0 W); "
        "integrated over the poll interval",
    ),
)


@dataclass
class DeviceData:
    device_id: int
    kind: str
    model: str
    name: str
    values: dict[str, Measurement] = field(default_factory=dict)


class ZendureCoordinator(DataUpdateCoordinator[dict[int, DeviceData]]):
    """Fetches all supported devices of the account once per interval."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=poll_interval_of(entry),
        )
        try:
            key = parse_spki_base64(entry.data.get(CONF_APP_KEY) or APP_PUBLIC_KEY_B64)
        except (ValueError, IndexError, KeyError, TypeError) as err:
            raise ConfigEntryError(
                translation_domain=DOMAIN, translation_key="invalid_app_key"
            ) from err
        self._key = key
        self._api = ZendureApi(async_get_clientsession(hass), key)
        self._account: str = entry.data[CONF_ACCOUNT]
        self._password: str = entry.data[CONF_PASSWORD]
        self._logged_in = False
        self._login_generation = 0
        self._mqtt_credentials: MqttCredentials | None = None
        self.mqtt_tls = bool(entry.options.get(CONF_MQTT_TLS, False))
        self._live_feed: ZendureMqttFeed | None = None
        self._live_signature: tuple[int, tuple[int, ...]] | None = None
        self._live: dict[int, tuple[float, dict[str, Measurement]]] = {}
        self._detail_seen: dict[int, float] = {}
        self._malformed_devices: set[int] = set()
        self._energy = EnergyTotals()
        self._energy_loaded = False
        self._energy_saved_s: float | None = None
        self._energy_store: Store[dict[str, Any]] = Store(
            hass, ENERGY_STORE_VERSION, f"{DOMAIN}.energy.{entry.entry_id}"
        )
        entry.async_on_unload(self._async_stop_live)
        entry.async_on_unload(self._async_save_energy)

    async def _async_update_data(self) -> dict[int, DeviceData]:
        try:
            if not self._logged_in:
                await self._async_login()
            return await self._async_fetch()
        except AuthError:
            # The session was rejected in the middle of the poll: sign in once more, then give up.
            self._logged_in = False
            _LOGGER.debug("Zendure rejected the session, signing in again")
            try:
                await self._async_login()
                return await self._async_fetch()
            except AuthError as err:
                raise self._auth_failed() from err
            except ApiError as err:
                raise _update_failed(err) from err
        except ApiError as err:
            raise _update_failed(err) from err

    def _auth_failed(self) -> ConfigEntryAuthFailed:
        """Show a repair issue so the user sees that a new sign-in is needed, then start the flow."""
        async_create_reauth_issue(self.hass, self.config_entry)
        # The live feed still uses the rejected token. Stop it; the reauth reloads the entry.
        self.hass.async_create_task(self._async_stop_live())
        return ConfigEntryAuthFailed(translation_domain=DOMAIN, translation_key="auth_rejected")

    async def _async_login(self) -> None:
        try:
            session = await self._api.login(self._account, self._password)
        except AuthError as err:
            raise self._auth_failed() from err
        self._logged_in = True
        self._login_generation += 1
        mqtt_tls = bool(self.config_entry.options.get(CONF_MQTT_TLS, False))
        self.mqtt_tls = mqtt_tls
        self._mqtt_credentials = credentials_from_session(
            session,
            self._key,
            mqtt_tls=mqtt_tls,
        )

    async def _async_fetch(self) -> dict[int, DeviceData]:
        previous = self.data or {}
        result: dict[int, DeviceData] = {}
        if not self._energy_loaded:
            await self._async_load_energy()
        devices = await self._api.list_devices()
        await self._async_sync_live(devices)
        for device in devices:
            if device.is_meter:
                kind, model, load, mapper = (
                    KIND_METER,
                    MODEL_METER,
                    self._api.meter_detail,
                    map_meter,
                )
            elif device.is_solarflow:
                kind, model, load, mapper = (
                    KIND_SOLARFLOW,
                    MODEL_SOLARFLOW,
                    self._api.solarflow_detail,
                    map_solarflow,
                )
            else:
                _LOGGER.debug("Skipping unsupported device type %s", device.product_type)
                continue
            try:
                values = {m.key: m for m in mapper(await load(device))}
            except AuthError:
                raise
            except ApiError as err:
                # One failing device keeps its last values for a short time; the others still update.
                _LOGGER.debug("Detail request for one device failed (code %s)", err.code)
                self._keep_held_values(device.device_id, previous, result)
                continue
            except (AttributeError, IndexError, KeyError, TypeError, ValueError) as err:
                # An unexpected structure in one device's answer must not stop the other devices.
                if device.device_id not in self._malformed_devices:
                    self._malformed_devices.add(device.device_id)
                    _LOGGER.warning(
                        "Unexpected data for one device (%s), other devices keep updating",
                        type(err).__name__,
                    )
                self._keep_held_values(device.device_id, previous, result)
                continue
            self._malformed_devices.discard(device.device_id)
            self._detail_seen[device.device_id] = monotonic()
            if kind == KIND_SOLARFLOW:
                values.update(
                    {m.key: m for m in self._energy_measurements(device.device_id, values)}
                )
            result[device.device_id] = DeviceData(
                device_id=device.device_id,
                kind=kind,
                model=model,
                name=device.name or model,
                values=values,
            )
        if self._energy_loaded:
            self._save_energy_if_due()
        return self._with_live_values(result)

    def _keep_held_values(
        self, device_id: int, previous: dict[int, DeviceData], result: dict[int, DeviceData]
    ) -> None:
        seen = self._detail_seen.get(device_id)
        if device_id in previous and seen is not None and monotonic() - seen <= DETAIL_MAX_AGE_S:
            result[device_id] = previous[device_id]

    def _energy_measurements(
        self, device_id: int, values: dict[str, Measurement]
    ) -> list[Measurement]:
        if not self._energy_loaded:
            # Without the stored totals a total would start at zero; the sensors stay unknown instead.
            return []
        now_s = wall_time()
        device_key = str(device_id)
        # A gap is integrated up to three poll intervals, so a long interval is not lost.
        max_gap_s = max(MAX_GAP_S, 3 * poll_interval_of(self.config_entry).total_seconds())
        readings = {key: measurement.value for key, measurement in values.items()}
        out: list[Measurement] = []
        for total_key, channel, source_keys, status, evidence in ENERGY_CHANNELS:
            power_w = summed_power_w(readings, source_keys)
            if power_w is not None:
                self._energy.update(device_key, channel, power_w, now_s, max_gap_s)
            out.append(
                Measurement(
                    total_key, self._energy.total(device_key, channel), "kWh", status, evidence
                )
            )
        return out

    async def _async_load_energy(self) -> None:
        try:
            stored = await self._energy_store.async_load()
        except (OSError, HomeAssistantError) as err:
            # The file may still be intact: keep the state, and read it again on the next poll.
            _LOGGER.warning(
                "Stored energy totals could not be read (%s), retrying on the next poll",
                type(err).__name__,
            )
            return
        try:
            self._energy = EnergyTotals.from_dict(stored) if stored is not None else EnergyTotals()
        except ValueError as err:
            self._energy = EnergyTotals()
            _LOGGER.warning(
                "Stored energy totals could not be restored (%s), counting starts at zero",
                type(err).__name__,
            )
        self._energy_loaded = True

    def _save_energy_if_due(self) -> None:
        now = monotonic()
        if self._energy_saved_s is not None and now - self._energy_saved_s < ENERGY_SAVE_DELAY_S:
            return
        self._energy_saved_s = now
        self.hass.async_create_task(self._async_save_energy())

    async def _async_save_energy(self) -> None:
        if not self._energy_loaded:
            return
        try:
            await self._energy_store.async_save(self._energy.to_dict())
        except OSError as err:
            _LOGGER.warning("Energy totals could not be saved (%s)", type(err).__name__)

    async def _async_sync_live(self, devices: list[DeviceRef]) -> None:
        """Start or restart the live feed after a sign-in or a device change. Never raises."""
        credentials = self._mqtt_credentials
        if credentials is None:
            return
        live = [d for d in devices if d.is_meter or d.is_solarflow]
        signature = (self._login_generation, tuple(sorted(d.device_id for d in live)))
        if signature == self._live_signature:
            return
        await self._async_stop_live()
        feed = ZendureMqttFeed(self._on_live_message)
        try:
            feed.start(credentials, live)
        except Exception as err:
            _LOGGER.warning(
                "Live MQTT feed could not start (%s), cloud polling continues", type(err).__name__
            )
            return
        self._live_feed = feed
        self._live_signature = signature

    async def _async_stop_live(self) -> None:
        feed, self._live_feed = self._live_feed, None
        self._live_signature = None
        self._live.clear()
        if feed is not None:
            await self.hass.async_add_executor_job(feed.stop)

    def _on_live_message(self, device_id: int, kind: str, payload: dict[str, Any]) -> None:
        """Called from the MQTT thread; hands the message over to the event loop."""
        self.hass.loop.call_soon_threadsafe(self._async_apply_live, device_id, kind, payload)

    @callback
    def _async_apply_live(self, device_id: int, kind: str, payload: dict[str, Any]) -> None:
        if device_id not in (self.data or {}):
            return
        measurements = _live_measurements(kind, payload)
        self._live[device_id] = (
            monotonic(),
            {m.key: m for m in measurements if m.value is not None},
        )
        # Not async_set_updated_data: that would restart the cloud poll timer on every message.
        self.data = self._with_live_values(dict(self.data or {}))
        self.async_update_listeners()

    def _with_live_values(self, devices: dict[int, DeviceData]) -> dict[int, DeviceData]:
        """Overlay live values that are still fresh. The cloud poll supplies all other values."""
        now = monotonic()
        for device_id, (seen, live) in self._live.items():
            device = devices.get(device_id)
            if device is None or now - seen > MQTT_MAX_AGE_S:
                continue
            devices[device_id] = replace(device, values={**device.values, **live})
        return devices


def _live_measurements(kind: str, payload: dict[str, Any]) -> list[Measurement]:
    properties = payload.get("properties") or {}
    if kind == LIVE_REPORT:
        return map_mqtt_report(properties, payload.get("circuits") or [])
    if kind == LIVE_ENERGY:
        return map_mqtt_energy(properties)
    return []


def poll_interval_of(entry: ConfigEntry) -> timedelta:
    seconds = entry.options.get(CONF_POLL_INTERVAL_S, DEFAULT_POLL_INTERVAL_S)
    return timedelta(seconds=min(max(seconds, MIN_POLL_INTERVAL_S), MAX_POLL_INTERVAL_S))


def _update_failed(err: ApiError) -> UpdateFailed:
    if err.code is None:
        return UpdateFailed(translation_domain=DOMAIN, translation_key="cannot_connect")
    return UpdateFailed(
        translation_domain=DOMAIN,
        translation_key="api_error",
        translation_placeholders={"code": str(err.code)},
    )
