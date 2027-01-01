"""Polling coordinator: one login session, all detected devices, read-only."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import timedelta
from time import monotonic
from time import time as wall_time
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryError, HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import (
    DERIVED,
    ApiError,
    AuthError,
    DeviceRef,
    Measurement,
    ZendureApi,
    map_hems_system,
    map_meter,
    map_solarflow,
    parse_spki_base64,
)
from .const import (
    APP_PUBLIC_KEY_B64,
    CONF_ACCOUNT,
    CONF_APP_KEY,
    CONF_PASSWORD,
    CONF_POLL_INTERVAL_S,
    DEFAULT_POLL_INTERVAL_S,
    DOMAIN,
    MAX_POLL_INTERVAL_S,
    MIN_POLL_INTERVAL_S,
    MODEL_HEMS,
    MODEL_METER,
    MODEL_SOLARFLOW,
)
from .energy import MAX_GAP_S, PV_CHANNEL_KEYS, EnergyTotals, summed_power_w
from .repairs import async_create_reauth_issue

_LOGGER = logging.getLogger(__name__)

KIND_METER = "meter"
KIND_SOLARFLOW = "solarflow"
KIND_HEMS = "hems"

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
    device_id: int | str
    kind: str
    model: str
    name: str
    values: dict[str, Measurement] = field(default_factory=dict)


class ZendureCoordinator(DataUpdateCoordinator[dict[int | str, DeviceData]]):
    """Fetches all supported devices of the account once per interval."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=poll_interval_of(entry),
        )
        self._entry: ConfigEntry = entry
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
        self._cloud_data: dict[int | str, DeviceData] = {}
        self._detail_seen: dict[int | str, float] = {}
        self._malformed_devices: set[int | str] = set()
        self._known_refs: dict[int, DeviceRef] = {}
        self._energy = EnergyTotals()
        self._energy_loaded = False
        self._energy_saved_s: float | None = None
        self._energy_store: Store[dict[str, Any]] = Store(
            hass, ENERGY_STORE_VERSION, f"{DOMAIN}.energy.{entry.entry_id}"
        )
        entry.async_on_unload(self._async_save_energy)

    async def _async_update_data(self) -> dict[int | str, DeviceData]:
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
        async_create_reauth_issue(self.hass, self._entry)
        return ConfigEntryAuthFailed(translation_domain=DOMAIN, translation_key="auth_rejected")

    async def _async_login(self) -> None:
        try:
            await self._api.login(self._account, self._password)
        except AuthError as err:
            raise self._auth_failed() from err
        self._logged_in = True

    async def _async_fetch(self) -> dict[int | str, DeviceData]:
        previous = self.data or {}
        result: dict[int | str, DeviceData] = {}
        if not self._energy_loaded:
            await self._async_load_energy()
        self._seed_known_refs_from_registry()
        devices = await self._api.list_devices()
        by_id = {device.device_id: device for device in devices}
        # Keep polling devices that were seen before or still exist in the HA device registry,
        # even if the Zendure account/device lists temporarily omit them (observed while
        # "Add to HEMS" is disabled). The direct detail endpoints are read-only and do not
        # depend on HEMS-list membership.
        for device_id, ref in self._known_refs.items():
            by_id.setdefault(device_id, ref)
        listed_ids = {device.device_id for device in devices}
        missing_ids = [device_id for device_id in self._known_refs if device_id not in listed_ids]
        if missing_ids:
            _LOGGER.info(
                "Some known devices are missing from the cloud device list; trying direct detail poll (%d device(s))",
                len(missing_ids),
            )
        for device in by_id.values():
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
                raw_detail = await load(device)
                values = {m.key: m for m in mapper(raw_detail)}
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
            self._known_refs[device.device_id] = device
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
        hems_details = await self._async_hems_details()
        self._add_hems_devices(hems_details, previous, result)
        if self._energy_loaded:
            self._save_energy_if_due()
        self._cloud_data = dict(result)
        return dict(self._cloud_data)

    async def _async_hems_details(self) -> list[dict[str, Any]] | None:
        try:
            return await self._api.hems_system_details()
        except AuthError:
            raise
        except ApiError as err:
            _LOGGER.debug("HEMS system detail request failed (code %s)", err.code)
            return None

    def _add_hems_devices(
        self,
        details: list[dict[str, Any]] | None,
        previous: dict[int | str, DeviceData],
        result: dict[int | str, DeviceData],
    ) -> None:
        if details is None:
            for key, device in previous.items():
                if device.kind == KIND_HEMS:
                    self._keep_held_values(key, previous, result)
            return
        seen: set[str] = set()
        for detail in details:
            system_id = detail.get("id")
            if system_id is None:
                continue
            key = f"hems_{system_id}"
            values = {measurement.key: measurement for measurement in map_hems_system(detail)}
            if all(measurement.value is None for measurement in values.values()):
                continue
            self._detail_seen[key] = monotonic()
            seen.add(key)
            result[key] = DeviceData(
                device_id=key,
                kind=KIND_HEMS,
                model=MODEL_HEMS,
                name="HEMS System",
                values=values,
            )
        for key, device in previous.items():
            if device.kind == KIND_HEMS and key not in seen:
                self._keep_held_values(key, previous, result)

    def _seed_known_refs_from_registry(self) -> None:
        """Recover supported device IDs after a cloud-list gap or integration reload.

        The HA device registry survives while the cloud temporarily omits devices, for example
        while the Zendure app setting "Add to HEMS" is disabled.  The detail endpoints accept
        the device ID directly, so product/device keys are not needed for this read-only fallback.
        """
        registry = dr.async_get(self.hass)
        for device_entry in dr.async_entries_for_config_entry(registry, self._entry.entry_id):
            model = str(device_entry.model or "")
            name = str(device_entry.name or device_entry.name_by_user or model)
            description = f"{model} {name}".lower()
            if "smart meter" in description or "meter d0" in description:
                product_type, standard = 25, "D"
            elif "solarflow" in description:
                product_type, standard = 22, "O"
            else:
                continue
            for domain, identifier in device_entry.identifiers:
                if domain != DOMAIN:
                    continue
                try:
                    device_id = int(identifier)
                except (TypeError, ValueError):
                    continue
                self._known_refs.setdefault(
                    device_id,
                    DeviceRef(
                        device_id=device_id,
                        product_type=product_type,
                        standard=standard,
                        product_key="",
                        device_key="",
                        name=name,
                    ),
                )

    def _keep_held_values(
        self,
        device_id: int | str,
        previous: dict[int | str, DeviceData],
        result: dict[int | str, DeviceData],
    ) -> None:
        seen = self._detail_seen.get(device_id)
        if device_id in previous and seen is not None and monotonic() - seen <= DETAIL_MAX_AGE_S:
            result[device_id] = previous[device_id]

    def _energy_measurements(
        self, device_id: int | str, values: dict[str, Measurement]
    ) -> list[Measurement]:
        if not self._energy_loaded:
            # Without the stored totals a total would start at zero; the sensors stay unknown instead.
            return []
        now_s = wall_time()
        device_key = str(device_id)
        # A gap is integrated up to three poll intervals, so a long interval is not lost.
        max_gap_s = max(MAX_GAP_S, 3 * poll_interval_of(self._entry).total_seconds())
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


def poll_interval_of(entry: ConfigEntry) -> timedelta:
    raw = entry.options.get(CONF_POLL_INTERVAL_S, DEFAULT_POLL_INTERVAL_S)
    if isinstance(raw, bool) or not isinstance(raw, (int, str)):
        return timedelta(seconds=DEFAULT_POLL_INTERVAL_S)
    try:
        seconds = int(raw)
    except (TypeError, ValueError, OverflowError):
        return timedelta(seconds=DEFAULT_POLL_INTERVAL_S)
    if isinstance(raw, str) and str(seconds) != raw.strip():
        return timedelta(seconds=DEFAULT_POLL_INTERVAL_S)
    return timedelta(seconds=min(max(seconds, MIN_POLL_INTERVAL_S), MAX_POLL_INTERVAL_S))


def _update_failed(err: ApiError) -> UpdateFailed:
    if err.code is None:
        return UpdateFailed(translation_domain=DOMAIN, translation_key="cannot_connect")
    return UpdateFailed(
        translation_domain=DOMAIN,
        translation_key="api_error",
        translation_placeholders={"code": str(err.code)},
    )
