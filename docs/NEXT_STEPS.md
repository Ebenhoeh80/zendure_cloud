# Next Steps

> English primary version: [NEXT_STEPS.md](NEXT_STEPS.md) · Deutsche Fassung: [NEXT_STEPS.de.md](NEXT_STEPS.de.md)

Status date: 2026-12-17

## Completed in 1.0.2

- Enforced Paho certificate-chain verification against the pinned Zendure EMQ RootCA after the separate host-allowlist and chain preflight; the encryption-only TLS fallback was removed.
- Synchronized README, SECURITY, API/engineering notes, readiness and roadmap status text with the verified TLS behavior.
- Documented the Windows/WSL test workflow and added the documentation index.

## Priority 0 - release follow-up

1. **Verify 1.0.2 on a live HAOS instance**
   - Update an existing installation through HACS, restart Home Assistant and confirm diagnostics report version `1.0.2`.
   - Verify HEMS, MQTT reconnect, verified TLS mode and rollback to `v1.0.1`.
   - Record the live result separately from the unit-tested Paho configuration.

2. **Maintain the HACS catalog PR**
   - Keep [hacs/default#16528](https://github.com/hacs/default/pull/16528) as the only active submission; label assignment and HACS team review remain external approval steps.
   - The older [hacs/default#16514](https://github.com/hacs/default/pull/16514) was closed as superseded on 2026-12-17; keep #16528 as the only active submission.
   - Do not merge or close a public PR without explicit public-write approval.

3. **Complete the HACS Marketplace update**
   - Verify 1.0.2 is visible in HAOS Update/Marketplace after the HACS catalog merge.
   - Verify direct-install, update and rollback behavior.
   - Keep the active HACS PR synchronized with successful workflow runs and the latest release.

## Priority 1 - close 1.0 evidence gates

4. **Run a repeatable live-soak release verification**
   - Use `tools/live_soak.mjs` with a real config-entry ID.
   - Cover reload, MQTT outage/reconnect, HTTP 401/reauth, HEMS on/off, stale values and device removal/re-add.
   - Store evidence with dates and HAOS versions. The 12-cycle run is a repeatable soak, not a claim of continuous 14-day uptime.

5. **Add upgrade and migration regression coverage**
   - Test `0.9.x -> 0.10.x -> 0.11.x -> 0.12.x -> 1.0.x` migrations.
   - Verify legacy app-key compatibility, unique IDs, device/pack growth and shrink behavior.
   - Verify no duplicate or orphaned battery-pack entities after repeated reload/restart cycles.

6. **Complete independent measurement evidence**
   - Compare battery charge/discharge direction against the app.
   - Check PV2/PV4 at non-zero values.
   - Verify battery temperature units.
   - Compare `todayEnergy` and live `outputPower`/`chargePower` with app values.
   - Check grid input in more than one operating mode.

## Priority 2 - strengthen Gold and Platinum

7. **Raise test coverage per module**
   - Target more than 95% coverage for every module, not only 97% client-package coverage.
   - Add HAOS and migration harness coverage where native Windows `fcntl` issues require WSL.

8. **Replace or isolate Paho transport blocking**
   - Evaluate `aiomqtt` or another fully async MQTT implementation.
   - Preserve plain-TCP compatibility and verified TLS behavior.
   - Complete an `async-dependency` Platinum review only after actual async transport is implemented.

9. **Native-speaker translation review**
   - Review German, French and Spanish end-user strings.
   - Keep technical evidence labels consistent across all languages.

10. **Keep historical and current documentation separated**
    - Mark historical 0.12.0/0.13.x statements explicitly as historical.
    - Remove stale readiness/gate wording where it contradicts the current 1.0.2 status.
    - Keep English primary and German complete; French and Spanish should remain structurally parallel.

## Public-write approvals required

The following are external actions and must remain separate from autonomous code changes:

- HACS PR label assignment
- HACS PR review request
- HACS PR merge or close
- Issue comments or labels
- Releases or tags
- Public release comments
- GitHub branch protection changes

## Rollback rule

Do not publish a tag or merge public state until:

- Ruff and tests are green;
- Hassfest and HACS validation are green;
- the manifest version matches the tag;
- the release ZIP has been verified;
- the prior release remains available for rollback.
