"""Config flow for the Zendure HA integration."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Mapping
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .client import ApiError, AuthError, ZendureApi, parse_spki_base64
from .const import CONF_ACCOUNT, CONF_APP_KEY, CONF_PASSWORD, DOMAIN, VALIDATE_TIMEOUT_S

_LOGGER = logging.getLogger(__name__)

PASSWORD_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_ACCOUNT): TextSelector(),
        vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR,
        vol.Required(CONF_APP_KEY): TextSelector(TextSelectorConfig(multiline=True)),
    }
)
STEP_REAUTH_SCHEMA = vol.Schema({vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR})


def _title_for(account: str) -> str:
    """Return a masked entry title that shows only the start of the account."""
    return f"{account.split('@', 1)[0][:3]}…"


class ZendureHaConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up a Zendure account with its public app key."""

    VERSION = 1

    _reauth_entry: ConfigEntry | None = None

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask for account, password and app key, then validate them."""
        errors: dict[str, str] = {}
        if user_input is not None:
            user_id, errors = await self._async_validate(
                user_input[CONF_ACCOUNT], user_input[CONF_PASSWORD], user_input[CONF_APP_KEY]
            )
            if not errors:
                await self.async_set_unique_id(user_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=_title_for(user_input[CONF_ACCOUNT]),
                    data={
                        CONF_ACCOUNT: user_input[CONF_ACCOUNT],
                        CONF_PASSWORD: user_input[CONF_PASSWORD],
                        CONF_APP_KEY: user_input[CONF_APP_KEY],
                    },
                )
        suggested = {key: value for key, value in (user_input or {}).items() if key != CONF_PASSWORD}
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(STEP_USER_SCHEMA, suggested),
            errors=errors,
        )

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> ConfigFlowResult:
        """Start re-authentication after the stored login was rejected."""
        self._reauth_entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask only for the password and update the existing entry."""
        entry = self._reauth_entry
        if entry is None:
            return self.async_abort(reason="reauth_failed")
        errors: dict[str, str] = {}
        if user_input is not None:
            _, errors = await self._async_validate(
                entry.data[CONF_ACCOUNT], user_input[CONF_PASSWORD], entry.data[CONF_APP_KEY]
            )
            if not errors:
                self.hass.config_entries.async_update_entry(
                    entry, data={**entry.data, CONF_PASSWORD: user_input[CONF_PASSWORD]}
                )
                await self.hass.config_entries.async_reload(entry.entry_id)
                return self.async_abort(reason="reauth_successful")
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=STEP_REAUTH_SCHEMA,
            errors=errors,
        )

    async def _async_validate(self, account: str, password: str, app_key: str) -> tuple[str, dict[str, str]]:
        """Check key, login and devices. Returns the user id and the errors."""
        try:
            key = parse_spki_base64(app_key)
        except (ValueError, IndexError, KeyError, TypeError):
            return "", {"base": "invalid_key"}

        api = ZendureApi(key)
        stage = "login"
        try:
            async with asyncio.timeout(VALIDATE_TIMEOUT_S):
                session = await self.hass.async_add_executor_job(api.login, account, password)
                stage = "device list"
                devices = await self.hass.async_add_executor_job(api.list_devices)
        except AuthError:
            return "", {"base": "invalid_auth"}
        except TimeoutError:
            _LOGGER.warning("Zendure did not answer within %s s (stage: %s)", VALIDATE_TIMEOUT_S, stage)
            return "", {"base": "cannot_connect"}
        except (ApiError, OSError):
            return "", {"base": "cannot_connect"}
        except Exception as err:  # noqa: BLE001
            _LOGGER.debug("Unexpected error during Zendure validation: %s", type(err).__name__)
            return "", {"base": "unknown"}

        if not session.user_id:
            return "", {"base": "unknown"}
        if not any(device.is_meter or device.is_solarflow for device in devices):
            return "", {"base": "no_devices"}
        return session.user_id, {}
