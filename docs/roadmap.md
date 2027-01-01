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

- **MQTT live updates (removed 2026-12-29).** The earlier MQTT live feed was removed because the broker certificate cannot pass hostname verification. The integration uses HTTPS cloud polling only.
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

1. **MQTT TLS and pinning (superseded 2026-12-29).** The MQTT live feed was removed; HTTPS cloud polling is the only transport.
2. **HEMS and live soak (historical).** The 12-cycle HAOS heartbeat/reload soak passed on 2026-12-16 with the earlier MQTT build; a live soak of the HTTPS-polling-only build is pending.
3. **Migration and stale-state regression coverage.** Existing app-key, unique-ID, device-discovery and outage behavior are covered; the MQTT/HEMS entities were removed.
4. **CI gates.** Ruff, strict typing, 95% client coverage and HACS/Hassfest are green.
5. **Release readiness.** The current result is documented in [1.0 release readiness](1.0_RELEASE_READINESS.md).

## Next

### Priority 0 — protect the accepted HACS state

1. Keep `v2.1.0` and its release asset/rollback evidence intact.
2. Treat [hacs/default#16805](https://github.com/hacs/default/pull/16805) as merged and cataloged; if discovery is delayed, document the catalog-refresh interval rather than rewriting the repository as pending.
3. Do not publish a patch release without a code/security change and Gremium/live gate.

### Priority 1 — close remaining evidence gates

4. Run repeatable HTTPS-only soak for reauth, cloud outages, stale values, HEMS-off direct polling and removal/re-add.
5. Complete app comparisons for battery direction, PV2/PV4, battery temperature, `todayEnergy` and grid input modes.
6. Harden malformed stored poll options and test legacy values.
7. Keep this roadmap, API/engineering docs, changelogs and public README synchronized after every external event.

### Priority 2 — Gold/Platinum and product maturity

8. Keep integration/client coverage at or above 95%.
9. Review German, French and Spanish translations with native speakers.
10. Keep HTTPS polling only unless a broker certificate and maintainer security review support a future transport change.
11. Do not implement write candidates until a separate, explicitly authorized control project exists.
12. Add an API-contract guard for endpoint, field and read-only-scope regressions.

## Out of scope

- Writing to the Smart Meter D0 or changing D0 settings. The D0 is a read-only measuring source in this project.
- Writing to SolarFlow fields or changing settings from this read-only integration.
- Live control over HEMS or the network from this project. A separate, explicitly authorized control project may evaluate `socSet`, `minSoc` and `inverseMaxPower` only after live HEMS and rollback verification. See [CONTROL_SCOPE.md](CONTROL_SCOPE.md).
- Local control over the network. This belongs to a separate project.
