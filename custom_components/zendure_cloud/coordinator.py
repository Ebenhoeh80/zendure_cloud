"""Polling coordinator: one login session, all detected devices, read-only."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import ApiError, AuthError, Measurement, ZendureApi, map_meter, map_solarflow, parse_spki_base64
from .const import CONF_ACCOUNT, CONF_APP_KEY, CONF_PASSWORD, DOMAIN, FETCH_TIMEOUT_S, UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)

KIND_METER = "meter"
KIND_SOLARFLOW = "solarflow"


@dataclass
class DeviceData:
    device_id: int
    kind: str
    values: dict[str, Measurement] = field(default_factory=dict)


class ZendureCoordinator(DataUpdateCoordinator[dict[int, DeviceData]]):
    """Fetches all supported devices of the account once per interval."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=UPDATE_INTERVAL)
        self._account: str = entry.data[CONF_ACCOUNT]
        self._password: str = entry.data[CONF_PASSWORD]
        self._api = ZendureApi(parse_spki_base64(entry.data[CONF_APP_KEY]))
        self._logged_in = False

    async def _async_update_data(self) -> dict[int, DeviceData]:
        try:
            return await self._async_fetch()
        except AuthError:
            # Token expired or session taken over by the app: log in once more, then give up.
            self._logged_in = False
            try:
                return await self._async_fetch()
            except AuthError as err:
                raise ConfigEntryAuthFailed("Zendure rejected the stored credentials") from err
            except ApiError as err:
                raise UpdateFailed(f"Zendure API error {err.code}") from err
            except OSError as err:
                raise UpdateFailed("Zendure is not reachable") from err
        except ApiError as err:
            raise UpdateFailed(f"Zendure API error {err.code}") from err
        except OSError as err:
            raise UpdateFailed("Zendure is not reachable") from err

    async def _async_fetch(self) -> dict[int, DeviceData]:
        async with asyncio.timeout(FETCH_TIMEOUT_S):
            return await self.hass.async_add_executor_job(self._fetch)

    def _fetch(self) -> dict[int, DeviceData]:
        """Blocking. Runs in the executor."""
        if not self._logged_in:
            self._api.login(self._account, self._password)
            self._logged_in = True
        result: dict[int, DeviceData] = {}
        for device in self._api.list_devices():
            if device.is_meter:
                measurements = map_meter(self._api.meter_detail(device))
                kind = KIND_METER
            elif device.is_solarflow:
                measurements = map_solarflow(self._api.solarflow_detail(device))
                kind = KIND_SOLARFLOW
            else:
                _LOGGER.debug("Skipping unsupported device type %s", device.product_type)
                continue
            result[device.device_id] = DeviceData(
                device_id=device.device_id,
                kind=kind,
                values={m.key: m for m in measurements},
            )
        return result
