# Roadmap

> English primary version: [roadmap.md](roadmap.md) · Deutsche Fassung: [roadmap.de.md](roadmap.de.md) · Version française: [roadmap.fr.md](roadmap.fr.md) · Versión en español: [roadmap.es.md](roadmap.es.md)

Goal: the most reliable read-only Zendure cloud integration for Home Assistant. Every item states what is done and how it was checked.

## Done in 0.4.0-beta.1

- **Own and shared devices.** Devices that an account can see through its home system (guest or family access) are found and merged with the own devices by device id. Maintainer test on a live instance (not reproducible from the repository): the guest account and the main account receive the same system and the same device ids.
- **Duplicate protection.** A second entry for devices that are already set up is refused with a clear message. Maintainer test with the guest account on a live instance.
- **Repair for a new sign-in.** When the cloud rejects the stored password, a repair appears in Home Assistant. Fixing it starts the sign-in. Covered by tests.
- **Full account name.** The entry title shows the complete account name, also for entries created earlier.
- **Lint and release.** Ruff checks and formatting pass; the release workflow builds the zip from the changelog section.

## Done since 0.4.1 (in 0.5.0)

- **Live updates through MQTT (read-only).** The cloud's MQTT broker delivers live values for the smart meter and the SolarFlow between the polls every 60 seconds. The integration only subscribes and never publishes. Checked: covered by unit and integration tests (`tests/test_mqtt_live.py`, `tests_ha/test_mqtt_integration.py`). This repository does not document a comparison of the live values with the app.
- **Battery flows named by direction.** `outputPackPower` is the charge power: verified against one app value (11 W while charging), and external projects agree. `packInputPower` is the discharge power: derived from external projects and one measured discharge event, not compared with the app. The battery power sum (positive = charging) stays a hypothesis.
- **Removed entities return without a restart.** An entity removed from the entity registry is created again at the next update, as long as the device delivers its value. Covered by `tests_ha/test_sensor_platform.py`.

## Done since 0.6.0 (in 0.7.0)

- **Adjustable polling interval.** Settings > Devices & services > Zendure Cloud (read-only) > Configure, field "Poll interval". Default 60 seconds, range 10 to 300 seconds. Measured at 10, 30 and 60 seconds: all answers were successful. The freshness of the values is not established (see [FINDINGS.md](FINDINGS.md), section 14). Covered by `tests_ha/test_options.py`.
- **Calculated battery energy totals.** "Battery charged total" and "Battery discharged total" for the Energy dashboard, integrated from the battery power. Covered by `tests/test_energy.py` and `tests_ha/test_energy_sensors.py`. They are estimates and not yet compared with the app.
- **Removal of devices the cloud no longer provides.** A device can only be removed when the cloud no longer delivers it. Covered by `tests_ha/test_devices.py`.
- **Translatable error messages.** Errors use keys in the exceptions block. Covered by `tests_ha/test_translations.py`, which checks that every language has the same keys.
- **Findings documented.** Entity IDs that do not match their names are listed in the [entity catalog](entity-catalog.md). Battery state codes and the interval measurements are in [FINDINGS.md](FINDINGS.md), sections 13 and 14.

## Done since 0.7.0 (in 0.7.1)

- **Verification of PV1 and PV3 against the app.** One reading on 2026-12-11 matched the app for each (110 vs 111 W, 125 vs 126 W). Both are enabled by default. Covered by `tests/test_mapping.py` and `tests_ha/test_integration.py`. Method and limits: [FINDINGS.md](FINDINGS.md), section 17.

## Completed 1.0.1 gates

1. **MQTT TLS and pinning.** Live port-8883 RootCA/leaf/issuer/RSA verification is established; plain TCP 1883 remains the compatible default.
2. **HEMS and live soak.** The 12-cycle HAOS heartbeat/reload soak passed.
3. **Migration and stale-state regression coverage.** Existing app-key, unique-ID, HEMS, device-discovery and outage behavior are covered.
4. **CI gates.** Ruff, strict typing, 95% client coverage and HACS/Hassfest are green.
5. **Release readiness.** The current result is documented in [1.0 release readiness](1.0_RELEASE_READINESS.md).

## Completed in 1.0.2

1. **Verified TLS transport enforcement.** The Paho connection now requires a broker certificate chain signed by the pinned Zendure EMQ RootCA; hostname matching stays disabled only after the separate host-allowlist and chain preflight, and the encryption-only fallback is removed.
2. **Documentation and test-workflow alignment.** README, SECURITY, readiness, roadmap, status texts and the Windows/WSL contribution notes are synchronized.

## Next

### Priority 0 - release follow-up

1. Verify 1.0.2 on a live HAOS instance (HEMS, MQTT reconnect, verified TLS, rollback to 1.0.1) and record the result separately from unit tests.
2. Keep [hacs/default#16528](https://github.com/hacs/default/pull/16528) as the only active HACS submission; label assignment and HACS team review are external approval steps.
3. The duplicate [hacs/default#16514](https://github.com/hacs/default/pull/16514) was closed as superseded on 2026-12-17; keep [hacs/default#16528](https://github.com/hacs/default/pull/16528) active.
4. Verify 1.0.2 is visible in HAOS Update/Marketplace after the HACS catalog merge and keep the active PR body synchronized.

### Priority 1 - close 1.0 evidence gates

5. Run a repeatable live soak (reload, MQTT outage/reconnect, HTTP 401/reauth, HEMS on/off, stale values, device removal/re-add) with `tools/live_soak.mjs`.
6. Test `0.9.x -> 0.10.x -> 0.11.x -> 0.12.x -> 1.0.x` migrations; preserve unique IDs and avoid duplicate or orphaned pack entities.
7. Complete app comparisons for battery direction, PV2/PV4 at non-zero values, battery temperature unit, `todayEnergy`, live `outputPower`/`chargePower` and grid input in more than one mode.
8. Raise coverage above 95% for every module and keep WSL/CI parity explicit.

### Priority 2 - Gold/Platinum and product maturity

9. Evaluate an async MQTT implementation such as `aiomqtt`; preserve plain-TCP compatibility and verified TLS behavior.
10. Review German, French and Spanish translations with native speakers.
11. Complete Authorization-Cloud-Key parity only after live expiry, revoke, reauth and shared/guest verification.
12. Keep roadmap, readiness documents, changelogs and public README synchronized after every release.

## Out of scope

- Writing to the device or changing settings. The integration stays read-only.
- Local control over the network. This belongs to a different project.
