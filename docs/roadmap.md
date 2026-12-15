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

## 0.12.0 release gate

1. **MQTT security decision.** Live-test port 8883 and certificate verification. Keep plain TCP 1883 as the compatible default until TLS is established.
2. **Reauth and stale-state soak.** Exercise password change, HTTP 401, MQTT outage, reconnect, restart and Shared-device changes for at least 14 days or an equivalent repeatable regression cycle.
3. **Migration verification.** Test legacy app-key migration, unique IDs, pack growth/shrink and stale devices.
4. **CI gates.** Add strict typing and a minimum coverage threshold; keep the 98% client-coverage baseline as an initial guard, not a substitute for live verification.
5. **1.0.0 gate.** Publish 1.0.0-RC only after the above gates and the [1.0 release readiness assessment](1.0_RELEASE_READINESS.md) pass.

## Next

1. **Verification of the battery direction.** The charge flow matched the app once (11 W while charging). One natural AC charging phase was observed against a measuring plug, without an app comparison; charging from PV surplus remains unchecked. A discharge under a known load has not been compared with the app. Further comparisons remain open.
2. **Verification of the PV channels.** PV1 and PV3 matched the app at one reading. PV2 and PV4 matched the app at 0 W only (one reading). Daylight measurements against the app at non-zero values are still needed for all channels; they decide whether the values are real.
3. **Guest-only setup.** The guest account works, but a second entry for the same devices is refused. Removing the main account entry first would allow a guest-only setup. This needs a decision by the owner of the installation.
4. **Battery temperature unit.** Three readings exist (Kelvin, offset formula, plain division by 10). A comparison with the app at a known temperature decides.
5. **Test coverage above 95 percent.** Several modules are below 95 percent (coordinator, crypto, MQTT feed).
6. **Platinum rules.** The async dependency (paho-mqtt runs in its own thread) and strict typing are not yet done.
7. **Native-speaker review of the translations.** The translations are machine-made and not yet reviewed by native speakers.
8. **Authorization-Cloud-Key replacement parity.** Live discovery/MQTT is verified, but HTTP bearer/detail parity is empirically rejected (`code=401`). Shared/guest and expiry/revocation parity remain open. Evidence is in [APP_TOKEN_EMPIRICAL_VERIFICATION.md](APP_TOKEN_EMPIRICAL_VERIFICATION.md), [LOGIN_METHOD_COMPARISON.md](LOGIN_METHOD_COMPARISON.md) and [ENTITY_LOGIN_COMPARISON.md](ENTITY_LOGIN_COMPARISON.md); gates are in [APP_TOKEN_PARITY_PLAN.md](APP_TOKEN_PARITY_PLAN.md).

## Out of scope

- Writing to the device or changing settings. The integration stays read-only.
- Local control over the network. This belongs to a different project.
