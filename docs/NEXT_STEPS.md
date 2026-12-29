# Next Steps

> English primary version: [NEXT_STEPS.md](NEXT_STEPS.md) · Deutsche Fassung: [NEXT_STEPS.de.md](NEXT_STEPS.de.md)

Status date: 2026-12-29

## Current state

- The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w` / `sf_charge_power_w` entities were removed after maintainer review: the broker certificate has no public DNS SAN, so verified hostname matching is impossible. The integration uses HTTPS cloud polling only, has no third-party runtime dependency and keeps `iot_class: cloud_polling`.
- Existing cloud-polled entities, device discovery, reauth repair, dynamic devices, migration and diagnostics behavior remain in place and are covered by regression tests.
- Removed entities may leave orphaned entity-registry entries for upgraders; they can be deleted manually. This is documented in the READMEs.

## Priority 0 — merge the polling-only branch and update the HACS submission

1. Merge the polling-only branch after all local and CI gates pass.
2. Update the HACS default catalog PR with the review response (English primary plus German summary) and live post-readback.
3. Do not create a tag or release until a four-perspective Gremium and a dated live HAOS readback of the candidate commit exist.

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
