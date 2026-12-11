"""Polling coordinator: one login session, all detected devices, read-only."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field, replace
from time import monotonic
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import (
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
    CONF_ACCOUNT,
    CONF_APP_KEY,
    CONF_PASSWORD,
    DOMAIN,
    MODEL_METER,
    MODEL_SOLARFLOW,
    UPDATE_INTERVAL,
)
from .repairs import async_create_reauth_issue

_LOGGER = logging.getLogger(__name__)

KIND_METER = "meter"
KIND_SOLARFLOW = "solarflow"

# A live MQTT value older than this is no longer shown; the cloud poll supplies the value again.
MQTT_MAX_AGE_S = 120

# After a failed detail request, the last values of a device are kept for this long at most.
DETAIL_MAX_AGE_S = 120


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
            hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=UPDATE_INTERVAL
        )
        try:
            key = parse_spki_base64(entry.data[CONF_APP_KEY])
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
        self._live_feed: ZendureMqttFeed | None = None
        self._live_signature: tuple[int, tuple[int, ...]] | None = None
        self._live: dict[int, tuple[float, dict[str, Measurement]]] = {}
        self._detail_seen: dict[int, float] = {}
        self._malformed_devices: set[int] = set()
        entry.async_on_unload(self._async_stop_live)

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
        self._mqtt_credentials = credentials_from_session(session, self._key)

    async def _async_fetch(self) -> dict[int, DeviceData]:
        previous = self.data or {}
        result: dict[int, DeviceData] = {}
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
            result[device.device_id] = DeviceData(
                device_id=device.device_id,
                kind=kind,
                model=model,
                name=device.name or model,
                values=values,
            )
        return self._with_live_values(result)

    def _keep_held_values(
        self, device_id: int, previous: dict[int, DeviceData], result: dict[int, DeviceData]
    ) -> None:
        seen = self._detail_seen.get(device_id)
        if device_id in previous and seen is not None and monotonic() - seen <= DETAIL_MAX_AGE_S:
            result[device_id] = previous[device_id]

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


def _update_failed(err: ApiError) -> UpdateFailed:
    if err.code is None:
        return UpdateFailed(translation_domain=DOMAIN, translation_key="cannot_connect")
    return UpdateFailed(
        translation_domain=DOMAIN,
        translation_key="api_error",
        translation_placeholders={"code": str(err.code)},
    )
