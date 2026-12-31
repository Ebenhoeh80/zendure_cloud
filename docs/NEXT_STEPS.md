# Next Steps

> English primary version: [NEXT_STEPS.md](NEXT_STEPS.md) · Deutsche Fassung: [NEXT_STEPS.de.md](NEXT_STEPS.de.md)

Status date: 2026-12-31

## Current state

- Release `2.0.0` removed the MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w` / `sf_charge_power_w` entities after maintainer review: the broker certificate has no public DNS SAN, so verified hostname matching is impossible. The integration uses HTTPS cloud polling only, has no third-party runtime dependency and keeps `iot_class: cloud_polling`.
- PR #36 (merge commit `266477b`) restored `sf_output_power_w` and `sf_charge_power_w` from HTTPS detail fields (`outputPower`/`chargePower`) as `hypothesis` diagnostic sensors and added three read-only HEMS sensors on a separate HEMS device: `hems_charge_limit_w`, `hems_discharge_limit_w` and `hems_current_limit_a` from `hems/system/detail`. `sf_hems_active` remains removed because no confirmed HTTPS equivalent exists.
- Release metadata PR #37 prepares `2.1.0` in the manifest, all four changelogs, READMEs, `info.*` and `quality_scale.yaml`.
- Live gate for the exact runtime candidate (`cf80397`, 20 matching text files) passed on 2026-12-31 after full HAOS backup `ffe997a9`: entry `loaded`, 55 entities and 0 unavailable, HEMS values `1200 W` / `800 W` / `63 A` with `verified`, reload stable, diagnostics `issues: []`, `last_update_success: true`, no Zendure errors in the system log. The two restored SolarFlow sensors are present with `0.0` and `hypothesis`; existing registry entries remained enabled, so they should not be used for automation.
- Existing cloud-polled entities, device discovery, reauth repair, dynamic devices, migration and diagnostics behavior remain in place and are covered by regression tests. Removed entities may leave orphaned entity-registry entries for upgraders; they can be deleted manually. This is documented in the READMEs.
- The canonical HACS default catalog PR #16805 remains open with `CHANGES_REQUESTED`; the maintainer merge is external.

## Priority 0 - finish the 2.1.0 release

1. Merge release metadata PR #37 after green CI and final Gremium confirmation, then tag `v2.1.0` on the `main` merge commit.
2. After the tag workflow publishes the release, update through HACS, restart Home Assistant and read back version `2.1.0`, the 55 entities, HEMS values, reload stability and diagnostics.
3. Keep the rollback path to `v2.0.0` and full backup `ffe997a9` ready until the post-release readback is complete.

## Priority 1 — close the open evidence gates

4. **Live HAOS readback and soak**
   - Use `tools/live_soak.mjs` with a real config-entry ID on the candidate build.
   - Cover reload, cloud outages, HTTP 401/reauth, stale values and device removal/re-add.
   - Record dates, HAOS version and redacted results. Historical 2026-12-16 evidence covered the earlier MQTT build.

5. **Upgrade and migration regression coverage**
   - Verify `0.9.x -> ... -> 1.0.x` upgrades, legacy app-key compatibility, unique IDs and device/pack growth and shrink.
   - Verify no duplicate or orphaned battery-pack entities after repeated reload/restart cycles.

6. **Independent measurement evidence**
   - Compare battery charge/discharge direction, PV2/PV4 at non-zero values, battery temperature units, `todayEnergy` and grid input modes against the app.

7. **HACS Marketplace verification**
   - After the catalog PR is merged, verify discovery, update and rollback behavior in HAOS.

## Priority 2 — strengthen Gold and Platinum

8. **Coverage per module**
   - Keep the 95-percent coverage gates for the integration and client packages green.

9. **Native-speaker translation review**
   - Review German, French and Spanish user-facing strings and keep technical evidence labels consistent.

## Public-write approvals

Public PR/issue comments, labels, review requests, merges and releases follow the project's risk-based approval rules and require live pre-check and post-action readback. Tags and releases additionally require the four-perspective Gremium.

## Rollback rule

Do not publish a tag or merge public state until Ruff, tests, Hassfest and HACS validation are green, the manifest version matches the tag, the release ZIP is verified and the prior release remains available for rollback.
