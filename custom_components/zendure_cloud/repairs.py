"""Repairs: ask for a new sign-in when the Zendure cloud rejected the stored login.

The repair itself asks for no password. Its fix flow only confirms and then starts
the regular re-authentication flow of the config entry, which asks for the password.
"""

from __future__ import annotations

from homeassistant.components.repairs import ConfirmRepairFlow, RepairsFlowResult
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

from .const import CONF_ACCOUNT, DOMAIN

ISSUE_ID_PREFIX = "reauth_required_"


def _issue_id(entry: ConfigEntry) -> str:
    """Return the issue id, which is unique per config entry."""
    return f"{ISSUE_ID_PREFIX}{entry.entry_id}"


@callback
def async_create_reauth_issue(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Show a fixable error asking for a new sign-in. Must be called in the event loop."""
    ir.async_create_issue(
        hass,
        DOMAIN,
        _issue_id(entry),
        is_fixable=True,
        severity=ir.IssueSeverity.ERROR,
        translation_key="reauth_required",
        translation_placeholders={"account": entry.data[CONF_ACCOUNT]},
    )


@callback
def async_delete_reauth_issue(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Remove the sign-in issue. Deleting an issue that does not exist is harmless."""
    ir.async_delete_issue(hass, DOMAIN, _issue_id(entry))


class ReauthRepairFlow(ConfirmRepairFlow):
    """Confirm the repair, then start the re-authentication of the config entry."""

    def __init__(self, entry_id: str) -> None:
        """Remember the config entry that should sign in again."""
        super().__init__()
        self._entry_id = entry_id

    async def async_step_confirm(
        self, user_input: dict[str, str] | None = None
    ) -> RepairsFlowResult:
        """Show the confirmation form, then start re-authentication."""
        if user_input is None:
            return await super().async_step_confirm()
        entry = self.hass.config_entries.async_get_entry(self._entry_id)
        if entry is None:
            ir.async_delete_issue(self.hass, DOMAIN, self.issue_id)
            return self.async_abort(reason="entry_missing")
        entry.async_start_reauth(self.hass)
        return self.async_create_entry(data={})


async def async_create_fix_flow(
    hass: HomeAssistant,
    issue_id: str,
    data: dict[str, str | int | float | None] | None,
) -> ReauthRepairFlow:
    """Create the fix flow for a sign-in issue of one config entry."""
    return ReauthRepairFlow(issue_id.removeprefix(ISSUE_ID_PREFIX))
