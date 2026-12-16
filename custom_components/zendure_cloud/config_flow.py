"""Config flow: account and password. The bundled public key and device list are checked.

Supports the initial setup, re-authentication after a password change and reconfiguration.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Mapping
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .client import ApiError, AuthError, ZendureApi, parse_spki_base64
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
    VALIDATE_TIMEOUT_S,
)

_LOGGER = logging.getLogger(__name__)

PASSWORD_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_ACCOUNT): TextSelector(),
        vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR,
    }
)
STEP_REAUTH_SCHEMA = vol.Schema({vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR})
STEP_RECONFIGURE_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_ACCOUNT): TextSelector(),
        vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR,
    }
)


def _title_for(account: str) -> str:
    """The entry title is the account name, shown in full."""
    return account


def _poll_interval_schema(current: int, mqtt_tls: bool) -> vol.Schema:
    """Poll interval and optional MQTT TLS mode are the only options."""
    return vol.Schema(
        {
            vol.Required(CONF_POLL_INTERVAL_S, default=current): NumberSelector(
                NumberSelectorConfig(
                    min=MIN_POLL_INTERVAL_S,
                    max=MAX_POLL_INTERVAL_S,
                    step=1,
                    unit_of_measurement="s",
                    mode=NumberSelectorMode.BOX,
                )
            ),
            vol.Optional(CONF_MQTT_TLS, default=mqtt_tls): bool,
        }
    )


class ZendureConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up a Zendure account using the bundled public app key."""

    VERSION = 2
    MINOR_VERSION = 0

    _device_ids: set[int] = set()

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> ZendureOptionsFlow:
        return ZendureOptionsFlow()

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask for account and password, using the bundled app public key."""
        errors: dict[str, str] = {}
        if user_input is not None:
            user_id, errors = await self._async_validate(
                user_input[CONF_ACCOUNT], user_input[CONF_PASSWORD]
            )
            if not errors:
                await self.async_set_unique_id(user_id)
                self._abort_if_unique_id_configured()
                if self._devices_owned_by_other_entry():
                    return self.async_abort(reason="device_already_configured")
                return self.async_create_entry(
                    title=_title_for(user_input[CONF_ACCOUNT]),
                    data={
                        CONF_ACCOUNT: user_input[CONF_ACCOUNT],
                        CONF_PASSWORD: user_input[CONF_PASSWORD],
                    },
                )
        suggested = {
            key: value for key, value in (user_input or {}).items() if key != CONF_PASSWORD
        }
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(STEP_USER_SCHEMA, suggested),  # type: ignore[arg-type]
            errors=errors,
        )

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> ConfigFlowResult:
        """Start re-authentication after the stored login was rejected."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask only for the password and update the existing entry."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            user_id, errors = await self._async_validate(
                entry.data[CONF_ACCOUNT], user_input[CONF_PASSWORD], entry.data.get(CONF_APP_KEY)
            )
            if not errors:
                if entry.unique_id and user_id != entry.unique_id:
                    return self.async_abort(reason="wrong_account")
                return self.async_update_reload_and_abort(
                    entry, data_updates={CONF_PASSWORD: user_input[CONF_PASSWORD]}
                )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=STEP_REAUTH_SCHEMA,  # type: ignore[arg-type]
            description_placeholders={"account": entry.data[CONF_ACCOUNT]},
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Change account credentials, preserving a legacy per-entry key when present."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            user_id, errors = await self._async_validate(
                user_input[CONF_ACCOUNT],
                user_input[CONF_PASSWORD],
                entry.data.get(CONF_APP_KEY),
            )
            if not errors:
                if entry.unique_id and user_id != entry.unique_id:
                    return self.async_abort(reason="wrong_account")
                return self.async_update_reload_and_abort(
                    entry,
                    title=_title_for(user_input[CONF_ACCOUNT]),
                    data_updates={
                        CONF_ACCOUNT: user_input[CONF_ACCOUNT],
                        CONF_PASSWORD: user_input[CONF_PASSWORD],
                    },
                    reason="reconfigure_successful",
                )
        suggested = {CONF_ACCOUNT: entry.data[CONF_ACCOUNT]}
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(STEP_RECONFIGURE_SCHEMA, suggested),  # type: ignore[arg-type]
            errors=errors,
        )

    async def _async_validate(
        self, account: str, password: str, legacy_key: str | None = None
    ) -> tuple[str, dict[str, str]]:
        """Check the app key, sign-in and device list; return the user id and errors."""
        try:
            key = parse_spki_base64(legacy_key or APP_PUBLIC_KEY_B64)
        except (ValueError, IndexError, KeyError, TypeError):
            _LOGGER.error("The bundled Zendure app public key is invalid")
            return "", {"base": "invalid_key"}

        api = ZendureApi(async_get_clientsession(self.hass), key)
        stage = "sign-in"
        try:
            async with asyncio.timeout(VALIDATE_TIMEOUT_S):
                session = await api.login(account, password)
                stage = "device list"
                devices = await api.list_devices()
        except AuthError:
            return "", {"base": "invalid_auth"}
        except TimeoutError:
            _LOGGER.warning(
                "Zendure did not answer within %s s (stage: %s)", VALIDATE_TIMEOUT_S, stage
            )
            return "", {"base": "cannot_connect"}
        except ApiError as err:
            if err.code is None:
                _LOGGER.warning("Zendure cannot be reached (stage: %s)", stage)
                return "", {"base": "cannot_connect"}
            _LOGGER.warning("Zendure answered with an error code %s (stage: %s)", err.code, stage)
            return "", {"base": "unknown"}

        if not session.user_id:
            return "", {"base": "unknown"}
        supported = {
            device.device_id for device in devices if device.is_meter or device.is_solarflow
        }
        if not supported:
            return "", {"base": "no_devices"}
        self._device_ids = supported
        return session.user_id, {}

    def _devices_owned_by_other_entry(self) -> bool:
        """True if one of the validated devices is already set up through another config entry."""
        registry = dr.async_get(self.hass)
        for entry in self._async_current_entries():
            for device_id in self._device_ids:
                if registry.async_get_device_by_identifier(
                    (DOMAIN, str(device_id)), entry.entry_id
                ):
                    return True
        return False


class ZendureOptionsFlow(OptionsFlow):
    """Set how often the Zendure cloud is polled."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(
                data={
                    CONF_POLL_INTERVAL_S: int(user_input[CONF_POLL_INTERVAL_S]),
                    CONF_MQTT_TLS: bool(user_input.get(CONF_MQTT_TLS, False)),
                }
            )
        current = self.config_entry.options.get(CONF_POLL_INTERVAL_S, DEFAULT_POLL_INTERVAL_S)
        mqtt_tls = bool(self.config_entry.options.get(CONF_MQTT_TLS, False))
        return self.async_show_form(
            step_id="init",
            data_schema=_poll_interval_schema(current, mqtt_tls),  # type: ignore[arg-type]
        )
