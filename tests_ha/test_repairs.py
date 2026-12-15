"""Repair for a rejected sign-in: creation, removal, the fix flow that starts re-authentication, and translations.

The fix flow runs through the real Repairs flow manager of Home Assistant.
"""

import json
import pathlib

from homeassistant import config_entries
from homeassistant.components.repairs import repairs_flow_manager
from homeassistant.components.repairs.const import DOMAIN as REPAIRS_DOMAIN
from homeassistant.helpers import issue_registry as ir
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.zendure_cloud.const import CONF_ACCOUNT, CONF_PASSWORD, DOMAIN
from custom_components.zendure_cloud.repairs import (
    async_create_fix_flow,
    async_create_reauth_issue,
    async_delete_reauth_issue,
)

COMPONENT = pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "zendure_cloud"
LANGUAGES = (
    "strings.json",
    "translations/en.json",
    "translations/de.json",
    "translations/fr.json",
    "translations/es.json",
)
ACCOUNT = "user@example.invalid"


def _add_entry(hass) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_ACCOUNT: ACCOUNT, CONF_PASSWORD: "stale-password"},
        unique_id="user-1",
    )
    entry.add_to_hass(hass)
    return entry


def _issue_id(entry: MockConfigEntry) -> str:
    return f"reauth_required_{entry.entry_id}"


async def _start_fix_flow(hass, issue_id: str) -> dict:
    await async_setup_component(hass, REPAIRS_DOMAIN, {})
    # Repairs only load the platform of an integration that is loaded; mark it loaded without setting up the entry.
    hass.config.components.add(DOMAIN)
    return await repairs_flow_manager(hass).async_init(DOMAIN, context={"issue_id": issue_id})


def _load(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _key_paths(tree: dict, prefix: str = "") -> set[str]:
    paths: set[str] = set()
    for key, value in tree.items():
        path = f"{prefix}{key}"
        if isinstance(value, dict):
            paths |= _key_paths(value, f"{path}.")
        else:
            paths.add(path)
    return paths


async def test_reauth_issue_is_created_with_account_placeholder(hass, enable_custom_integrations):
    entry = _add_entry(hass)
    async_create_reauth_issue(hass, entry)
    issue = ir.async_get(hass).async_get_issue(DOMAIN, _issue_id(entry))
    assert issue is not None
    assert issue.severity == ir.IssueSeverity.ERROR
    assert issue.is_fixable
    assert issue.translation_key == "reauth_required"
    assert issue.translation_placeholders == {"account": ACCOUNT}


async def test_reauth_issue_is_removed_and_removal_is_harmless(hass, enable_custom_integrations):
    entry = _add_entry(hass)
    async_create_reauth_issue(hass, entry)
    async_delete_reauth_issue(hass, entry)
    assert ir.async_get(hass).async_get_issue(DOMAIN, _issue_id(entry)) is None
    async_delete_reauth_issue(hass, entry)


async def test_removing_the_entry_removes_the_reauth_issue(hass, enable_custom_integrations):
    entry = _add_entry(hass)
    async_create_reauth_issue(hass, entry)
    assert ir.async_get(hass).async_get_issue(DOMAIN, _issue_id(entry)) is not None

    await hass.config_entries.async_remove(entry.entry_id)

    assert hass.config_entries.async_get_entry(entry.entry_id) is None
    assert ir.async_get(hass).async_get_issue(DOMAIN, _issue_id(entry)) is None


async def test_fix_flow_object_has_init_step(hass, enable_custom_integrations):
    entry = _add_entry(hass)
    flow = await async_create_fix_flow(hass, _issue_id(entry), None)
    assert callable(flow.async_step_init)


async def test_fix_flow_starts_reauth_of_the_entry(hass, enable_custom_integrations):
    entry = _add_entry(hass)
    async_create_reauth_issue(hass, entry)
    result = await _start_fix_flow(hass, _issue_id(entry))
    assert result["type"] == "form"
    assert result["step_id"] == "confirm"

    result = await repairs_flow_manager(hass).async_configure(result["flow_id"], {})
    await hass.async_block_till_done()

    assert result["type"] == "create_entry"
    assert ir.async_get(hass).async_get_issue(DOMAIN, _issue_id(entry)) is None
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert any(
        flow["context"]["source"] == config_entries.SOURCE_REAUTH
        and flow["context"]["entry_id"] == entry.entry_id
        for flow in flows
    )


async def test_fix_flow_for_missing_entry_aborts_and_removes_issue(
    hass, enable_custom_integrations
):
    entry = _add_entry(hass)
    async_create_reauth_issue(hass, entry)
    result = await _start_fix_flow(hass, _issue_id(entry))
    await hass.config_entries.async_remove(entry.entry_id)

    result = await repairs_flow_manager(hass).async_configure(result["flow_id"], {})

    assert result["type"] == "abort"
    assert result["reason"] == "entry_missing"
    assert ir.async_get(hass).async_get_issue(DOMAIN, _issue_id(entry)) is None


def test_issue_keys_match_in_every_language():
    key_sets = {name: _key_paths(_load(COMPONENT / name)["issues"]) for name in LANGUAGES}
    assert (
        key_sets["translations/en.json"]
        == key_sets["translations/de.json"]
        == key_sets["translations/fr.json"]
        == key_sets["translations/es.json"]
        == key_sets["strings.json"]
    )
    for name in LANGUAGES:
        issue = _load(COMPONENT / name)["issues"]["reauth_required"]
        assert "fix_flow" in issue
        assert "description" not in issue
