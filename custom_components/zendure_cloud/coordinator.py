"""Polling coordinator: one login session, all detected devices, read-only."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import ApiError, AuthError, Measurement, ZendureApi, map_meter, map_solarflow, parse_spki_base64
from .const import CONF_ACCOUNT, CONF_APP_KEY, CONF_PASSWORD, DOMAIN, MODEL_METER, MODEL_SOLARFLOW, UPDATE_INTERVAL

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
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=UPDATE_INTERVAL)
        try:
            key = parse_spki_base64(entry.data[CONF_APP_KEY])
        except (ValueError, IndexError, KeyError, TypeError) as err:
            raise ConfigEntryError("The stored app public key is invalid. Reconfigure the integration.") from err
        self._api = ZendureApi(async_get_clientsession(hass), key)
        self._account: str = entry.data[CONF_ACCOUNT]
        self._password: str = entry.data[CONF_PASSWORD]
        self._logged_in = False

    async def _async_update_data(self) -> dict[int, DeviceData]:
        try:
            return await self._async_fetch()
        except AuthError:
            # The token expired or the app took the session over: sign in once more, then give up.
            self._logged_in = False
            _LOGGER.debug("Zendure rejected the session, signing in again")
            try:
                return await self._async_fetch()
            except AuthError as err:
                raise ConfigEntryAuthFailed("Zendure rejected the stored credentials") from err
            except ApiError as err:
                raise _update_failed(err) from err
        except ApiError as err:
            raise _update_failed(err) from err

    async def _async_fetch(self) -> dict[int, DeviceData]:
        if not self._logged_in:
            await self._api.login(self._account, self._password)
            self._logged_in = True
        result: dict[int, DeviceData] = {}
        for device in await self._api.list_devices():
            if device.is_meter:
                measurements = map_meter(await self._api.meter_detail(device))
                kind, model = KIND_METER, MODEL_METER
            elif device.is_solarflow:
                measurements = map_solarflow(await self._api.solarflow_detail(device))
                kind, model = KIND_SOLARFLOW, MODEL_SOLARFLOW
            else:
                _LOGGER.debug("Skipping unsupported device type %s", device.product_type)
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
