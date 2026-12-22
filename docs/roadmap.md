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

## Next

### Priority 0 — finish the release path

1. Merge and release the verified TLS/documentation branch as `v1.0.2` after a manifest bump and green CI.
2. Keep [hacs/default#16528](https://github.com/hacs/default/pull/16528) as the only active HACS submission; label assignment and HACS team review are external approval steps.
3. Close or document obsolete [hacs/default#16514](https://github.com/hacs/default/pull/16514) as a duplicate/old submission.
4. Upgrade a live HAOS instance to the final stable release and verify HEMS, MQTT, discovery and rollback behavior.

### Priority 1 — close 1.0 evidence gates

5. Run repeatable live soak for reauth, MQTT outage/reconnect, stale values, shared-device changes and removal/re-add.
6. Test migration from 0.9.x through 0.12.x and 1.0.x; preserve unique IDs and avoid orphaned pack entities.
7. Complete app comparisons for battery direction, PV2/PV4, battery temperature, `todayEnergy`, live output/charge power and grid input modes.
8. Raise coverage for every module, not only for the client package, and keep WSL/CI parity explicit.

### Priority 2 — Gold/Platinum and product maturity

9. Evaluate an async MQTT implementation such as `aiomqtt`; keep plain-TCP compatibility and pinned-TLS behavior.
10. Review German, French and Spanish translations with native speakers.
11. Complete Authorization-Cloud-Key discovery/MQTT parity only after live expiry, revoke, reauth and shared/guest verification.
12. Keep this roadmap, readiness documents, changelogs and public README synchronized after every release.

## Out of scope

- Writing to the Smart Meter D0 or changing D0 settings. The D0 is a read-only measuring source in this project.
- Writing to SolarFlow fields or changing settings from this read-only integration.
- Live control over HEMS or the network from this project. A separate, explicitly authorized control project may evaluate `socSet`, `minSoc` and `inverseMaxPower` only after live HEMS and rollback verification. See [CONTROL_SCOPE.md](CONTROL_SCOPE.md).
- Local control over the network. This belongs to a separate project.
