"""Polling coordinator: one login session, all detected devices, read-only."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import (
    ApiError,
    AuthError,
    Measurement,
    ZendureApi,
    map_meter,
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
                "The stored app public key is invalid. Reconfigure the integration."
            ) from err
        self._api = ZendureApi(async_get_clientsession(hass), key)
        self._account: str = entry.data[CONF_ACCOUNT]
        self._password: str = entry.data[CONF_PASSWORD]
        self._logged_in = False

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
        return ConfigEntryAuthFailed("Zendure rejected the stored credentials")

    async def _async_login(self) -> None:
        try:
            await self._api.login(self._account, self._password)
        except AuthError as err:
            raise self._auth_failed() from err
        self._logged_in = True

    async def _async_fetch(self) -> dict[int, DeviceData]:
        previous = self.data or {}
        result: dict[int, DeviceData] = {}
        for device in await self._api.list_devices():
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
                measurements = mapper(await load(device))
            except AuthError:
                raise
            except ApiError as err:
                # One failing device keeps its last values; the others still update.
                _LOGGER.debug("Detail request for one device failed (code %s)", err.code)
                if device.device_id in previous:
                    result[device.device_id] = previous[device.device_id]
                continue
            result[device.device_id] = DeviceData(
                device_id=device.device_id,
                kind=kind,
                model=model,
                name=device.name or model,
                values={m.key: m for m in measurements},
            )
        return result


def _update_failed(err: ApiError) -> UpdateFailed:
    if err.code is None:
        return UpdateFailed("Zendure cloud is not reachable")
    return UpdateFailed(f"Zendure API error {err.code}")
