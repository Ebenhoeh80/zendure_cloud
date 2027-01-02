# Changelog

> English primary version: [CHANGELOG.md](CHANGELOG.md) · Deutsche Fassung: [CHANGELOG.de.md](CHANGELOG.de.md) · Version française: [CHANGELOG.fr.md](CHANGELOG.fr.md) · Versión en español: [CHANGELOG.es.md](CHANGELOG.es.md)

## [Unreleased]

- Hardened shared-device discovery: a 401 now remains an authentication error and reauthentication is not skipped; malformed or failed individual HEMS/shared system details no longer discard successful systems.
- Added HEMS/shared home-system pagination until the API's page/next indicators or the 50-item page end are reached.
- Changed reconfiguration to password-only so the existing account cannot appear editable while account switching is rejected.
- Added safe fallback to the 60-second poll interval for malformed legacy option values.
- Added meter/HEMS field-coverage guards and corrected API/engineering, HEMS-off, HACS and temperature-evidence documentation.
- Archived the historical `Zendure-HAOS` predecessor facts: developer-route/MQTT capture, ADB reconnaissance and migration to the HTTPS-only `zendure_cloud` integration are documented; no credentials, serials or raw captures were added.
- Fixed daily-energy reset semantics for the SolarFlow `sf_today_energy_kwh` value: it now uses `SensorStateClass.TOTAL` with `last_reset` at UTC midnight, consistent with the D0 daily counters. Live HAOS verification on 28 December 2026 confirmed the reset attribute and prevented reset drops from being interpreted as negative SolarFlow production.

## [2.1.0] - 2026-12-31

- Restored `sf_output_power_w` and `sf_charge_power_w` from HTTPS detail fields (`outputPower`/`chargePower`) as `hypothesis` diagnostic sensors disabled by default, because live reads showed 0 while the battery reported charging power.
- Added read-only HEMS system limit sensors (`hems_charge_limit_w`, `hems_discharge_limit_w`, `hems_current_limit_a`) from `hems/system/detail` on a separate HEMS device; live values matched the app (1200 W charge limit, 800 W discharge limit, 63 A). HEMS failures do not block meter or SolarFlow polling. The removed MQTT binary sensor `sf_hems_active` remains unavailable without a confirmed HTTPS equivalent.

## [2.0.0] - 2026-12-30

- Removed the MQTT live feed, HEMS binary sensor and live-only `sf_output_power_w`/`sf_charge_power_w` entities after maintainer review because the broker certificate cannot pass hostname verification. The integration now uses HTTPS cloud polling only (`iot_class: cloud_polling`) and has no third-party runtime dependency. Removed entities may leave orphaned entity-registry entries for upgraders; delete them manually.
- Added WSL setup and test wrappers for repeatable Linux/`fcntl` validation, including Python 3.14 and the compatible HAOS test dependency pin.
- Added setup-retry diagnostics and migration/dynamic-device/diagnostic regression coverage.
- Added integration-wide 95-percent coverage gates and a release preflight for manifest/tag and localized changelog consistency.
- Documented read-only scope for the D0 and the HEMS-aware SolarFlow control review. The D0 is explicitly treated as a measuring device without write requests; `socSet`, `minSoc` and `inverseMaxPower` are identified only as future, separate control candidates. No runtime behavior changes.
- Documentation-only follow-ups for the published `1.0.2`: current release status and a pre-tag preflight checklist.

## [1.0.3] - 2026-12-22

- Hardened live MQTT lifecycle with feed-generation invalidation and live-value timeout callbacks.
- Added setup-retry diagnostics, dynamic-device shrink/re-add and no-CERT-NONE TLS regression coverage.
- Added release consistency, WSL/HAOS test setup and complete integration coverage gates.
- Documented D0 read-only scope and HEMS-aware SolarFlow control boundaries in separate English/German plans.
- Kept all existing device, MQTT and Cloud behavior read-only; no device write path was added.

## [1.0.2] - 2026-12-17

- Enforced Paho certificate-chain verification against the pinned Zendure EMQ RootCA for verified MQTT TLS; hostname matching remains disabled only after the separate host-allowlist and chain preflight, and the encryption-only fallback was removed.
- Aligned README, SECURITY, API/engineering notes, readiness/roadmap status text and option translations with the verified TLS behavior.
- Added the public next-steps plan, Windows/WSL test workflow and documentation index; corrected stale 1.0.1 and duplicate documentation entries.

## [1.0.1] - 2026-12-16

- Hassfest manifest correction: removed cryptography as an integration requirement because it is already bundled by Home Assistant; kept Gold quality-scale metadata and sorted manifest keys.

## [1.0.0] - 2026-12-16

- First stable read-only release: verified live MQTT TLS pinning for the Zendure private EMQ RootCA, a 12-cycle live HAOS heartbeat/reload soak, Gold quality-scale metadata and complete HACS/Marketplace release assets.
- HEMS status remains derived only from fresh MQTT `properties/energy` heartbeats and expires after 60 seconds.
- HEMS-off discovery remains resilient through direct read-only detail polling and HA device-registry recovery.

## [0.13.1] - 2026-12-16

- Fixed the HEMS heartbeat timeout and binary-sensor entity-registry regression tests. No runtime behavior changed from 0.13.0.

## [0.13.0] - 2026-12-16

- Added a read-only per-SolarFlow binary sensor `sf_hems_active`. It derives HEMS activity only from fresh MQTT `properties/energy` heartbeats and returns off after 60 seconds without a report.
- Fix: keep known Smart Meter D0 and SolarFlow devices polling through read-only detail endpoints when Zendure's account or HEMS discovery list omits them after **Add to HEMS** is disabled. Existing Home Assistant device-registry entries are used to recover the device ID after reload; entities become unavailable only after a direct detail request and the existing 120-second hold interval fail.
- Security/quality quick wins: removed transient device-ID fields from diagnostics, added strict mypy validation and a 95-percent client-coverage gate.

## [0.12.0] - 2026-12-15

- Added an opt-in MQTT TLS mode on port 8883. Plain TCP on port 1883 remains the default and compatible mode.
- The 8883 test in this environment established encrypted transport, but certificate verification could not be established. 0.12.0 therefore uses the broker TLS mode without certificate verification; this must be clearly considered in the security assessment.
- MQTT credentials and the existing 120-second live overlay remain unchanged. The option reloads the integration and does not add App-Token, write or control support.


## [0.11.0] - 2026-12-15

- Added read-only per-battery-pack entities for SOC, power, current, pack state and heating state for packs 1–8. Direct `power` fields are used when present; otherwise power is derived from signed `batcur × totalVol / 100`. Pack serial numbers remain excluded.
- Added HTTP and MQTT mapping for nested `packData`, with 16-bit signed current conversion and explicit evidence status.
- Password login remains the primary and complete HTTP session; App-Token support remains a discovery/MQTT-only capability.

## [0.10.0] - 2026-12-15

- Added password-login MQTT overlays for SolarFlow SOC, SOC limits, PV, battery charge/discharge, AC/grid input, home/off-grid output, pack voltage/cell data and remaining times where those fields are present. HTTP detail polling remains the complete source; live values overlay only for 120 seconds.
- Added read-only entities for battery pack count (`sf_pack_num`) and remaining input time (`sf_remaining_input_min`). Both remain source/limit checked and require no writes.
- Quality: synthetic field coverage and live password-login MQTT/HTTP checks remain green; no App-Token login, write command or control action was added.

## [0.9.2] - 2026-12-15

- Fix: the two Smart Meter D0 daily energy sensors now use `SensorStateClass.TOTAL` with a UTC-midnight `last_reset` (01:00 CET / 02:00 CEST). This makes observed 1-hour reset drops statistical resets instead of negative energy increments. Daily reset behavior was live-verified for grid import and export on 13 and 14 December 2026; existing negative long-term statistics are not retroactively rewritten. README and Engineering docs now distinguish daily sensors from lifetime cumulative counters so a value like `19859 kWh` is not mistaken for a daily or yearly consumption.
- Fix: cloud measurements now accept finite numeric strings and reject boolean, empty, `NaN`, positive-infinity and negative-infinity values. Existing entity keys and unique IDs are unchanged.

## [0.9.1] - 2026-12-14

- Quick wins: corrected PV2/PV4, off-grid outlet and pack-temperature evidence statuses to `derived`, removed unconfirmed markers from clean entity names, and documented the dynamic-device test in quality-scale metadata.

## [0.9.0] - 2026-12-12

- The Zendure Android app public RSA key is bundled in the integration; setup and reconfiguration no longer ask for it. Version 1 entries remove a duplicate key copy when it matches the bundled key; different legacy overrides are preserved for compatibility. The public key is part of the public integration source; account credentials remain local. The key was taken from app protocol version 7.2.0; other platform or region variants were not independently checked, and a server-side rotation may require an update.
- SolarFlow AC input power (`gridInputPower`, `sf_grid_input_w`) is `derived`, not app-verified: during one natural charging phase on 2026-12-11 around 16:38:20 it showed 1000 W versus ~999.7 W at the measuring plug. Enabled by default for new installations; existing registry entries keep their setting. This is neither grid export nor total household grid draw; the plug displays positive values in both directions, and other operating modes remain unverified.

- Output to home (`outputHomePower`, `sf_home_power_w`) is verified against one approximate comparison on 2026-12-11 around 09:15: app 202 W, direct Home Assistant entity 203 W. This is output to the home, not total consumption or battery power alone; it does not confirm grid import/export direction.

- PV total power (`solarInputPower`, `sf_pv_power_w`) is verified against one approximately simultaneous comparison on 2026-12-11 around 09:15: app 266 W, direct Home Assistant entity 270 W (recorder at 09:15:10). Enabled by default for new installations; existing registry entries keep their setting. PV energy remains integrated from PV1–PV4 and has not been compared with the app's daily totals.

## [0.8.0] - 2026-12-11

- New: the PV energy total is calculated from the four PV channels and enabled by default for new installations. It can be used as the solar source in the Energy dashboard. The value is an estimate; it is not yet compared with the daily app totals.
- Changed: the PV energy total no longer uses `solarInputPower`, whose meaning is not confirmed. It sums PV1 to PV4; a missing channel counts as 0 W. The "(unverified)" marker is removed from its name. Entity keys and unique IDs are unchanged.
- Fix: energy totals are saved at least every 60 seconds at any poll interval; before, short poll intervals could postpone the save until shutdown.

## [0.7.3] - 2026-12-11

- Fix: a malformed live message no longer ends the MQTT listener; malformed key data raises a clear error.
- Tests: error paths of the MQTT feed, the key parsing and the outages of the cloud are covered.
- Quality: a device that appears after setup is added without reloading (tested).

## [0.7.2] - 2026-12-11

- PV2 and PV4 power are verified against the app. The basis is one reading of the app on 2026-12-11 (time not recorded), which showed 0 W for both channels; the integration showed 0 W too. Both entities are enabled by default for new installations; existing entities keep their setting. A comparison at a non-zero value is still open. The PV sum stays a hypothesis.
- The "(unverified)" marker is removed from the names "PV2 power" and "PV4 power". Entity keys and unique IDs are unchanged.
- Documentation: the verification record ([FINDINGS.md](docs/FINDINGS.md), section 17) and the [entity catalog](docs/entity-catalog.md) record PV2 and PV4 at 0 W. The README lists both as verified PV inputs, with the note "0 W at the time of the reading".
- Fix: a temporary read error no longer resets the energy totals to zero; totals are saved with a short delay and at shutdown.

## [0.7.1] - 2026-12-11

- PV1 and PV3 power are verified against the app: 110 W in the app and 111 W in the integration for PV1, 125 W and 126 W for PV3 (2026-12-11, 09:12). Both entities are enabled by default. PV2 and PV4 stay hypotheses, and so does the PV sum.
- Finding: the comparison with the app is documented: for each field the reading time, the app value, the integration value and the deviation. See [FINDINGS.md](docs/FINDINGS.md), section 17, and the [entity catalog](docs/entity-catalog.md). Daily totals are not compared yet.
- Correction: the app's grid feed-in (2.8 kWh) does not match the feed-in counter (0 kWh); still open. The daily grid draw matches the app (29.03 kWh).

## [0.7.0] - 2026-12-11

- The cloud poll interval is adjustable: Settings > Devices & services > Zendure Cloud (read-only) > Configure, field "Poll interval". Default 60 seconds, range 10 to 300 seconds. Shorter intervals send more requests to the Zendure cloud.
- Calculated battery energy totals for the Energy dashboard: "Battery charged total (calculated)" and "Battery discharged total (calculated)". They are integrated from the battery power between two polls (trapezoidal rule). A gap longer than 180 seconds is not integrated, because the power in between is unknown. The PV energy total (calculated, unverified) is a hypothesis and disabled by default.
- A device can only be removed if the cloud no longer provides it.
- Error messages use translation keys in the exceptions block, so they can be translated.
- Finding: some existing entity IDs do not match their names. The cause is early naming. The integration assigns values by the unique ID, not by the entity ID. The IDs stay unchanged so that automations do not break: `akku_ladeleistung` is the battery discharge power, `akku_entladeleistung` is the battery charge power, `netzeinspeisung` is the AC total input power.
- Finding: battery state code 2 reliably matches discharging; code 1 occurs both while charging and at rest; code 0 was not observed. The value is shown unchanged as a number; there is no text mapping.
- Measurement: poll intervals of 10, 30 and 60 seconds were tested for 5 minutes each. All responses were successful. The freshness of the values is not established by this test.

## [0.6.0] - 2026-12-10

- French and Spanish for the integration interface (setup, entities, repairs, error messages) and for all public documents. English stays the primary version; German, French and Spanish have equivalent content. The translations are machine-made and not yet reviewed by native speakers.
- A translation test checks that every language has the same keys as English.

## [0.5.1] - 2026-12-10

- Correction: the entity for a second off-grid outlet (`sf_off_grid_2_w`), added in 0.3.0b1, was wrong. The device has one off-grid outlet only. The entity is removed; the setup test now creates 40 entities instead of 41. An entity that was already created stays in the entity registry as unavailable and can be deleted there.
- The off-grid outlet (`sf_off_grid_w`, "Off-grid outlet") is verified: the maintainer confirmed that the device has one off-grid outlet, and the app's daily energy total of 179.51 Wh on 2026-12-10 was recorded. A daily energy total is not a comparison of power values; that comparison is still open. For new installations the entity is enabled by default; existing registry entries keep their setting.

## [0.5.0] - 2026-12-10

- Live values over the MQTT broker of the Zendure cloud for the smart meter and the SolarFlow, between the polls every 60 seconds. Read-only: the integration only subscribes and never publishes.
- Shared access (guest or family) through the home system: the shared part is optional. If it fails, the own devices keep working and an information message is logged without values or IDs. Setup with a guest account was checked by the maintainer on a live Home Assistant instance; this cannot be reproduced from the repository.
- Fix: the setup message for "no devices found" no longer says that guest access is not supported. It asks to check the access to the system.
- Fix: the repair for a new sign-in is removed when its config entry is removed.
- Robustness: unexpected answers from the cloud (for example a list or a number where an object is expected) are reported as API errors instead of stopping the update.
- Shared access: a failure is logged once as information, not on every poll, and the shared part is retried after 10 minutes. The own devices keep updating every 60 seconds.
- A device whose cloud detail request fails keeps its last values for at most 120 seconds. After that its entities show "unavailable" instead of old values.
- Battery flows are named by direction and justified. Charge power (`outputPackPower`) is verified against one app value (11 W while charging) and agrees with external projects. Discharge power (`packInputPower`) is derived from external projects and one measured discharge event, not compared with the app. The battery power sum (positive = charging) remains a hypothesis. This corrects the earlier statements on the battery direction in 0.3.0b2 and 0.3.0b3. Charging from PV surplus or from the grid has not been checked yet.
- Entity names "Battery charge power", "Battery discharge power" and "Output to home" carry no "(unverified)" marker, because their status is verified or derived.
- Status aligned with the evidence: meter values and state-of-charge values are `derived`, because no app comparison is documented for them. The battery temperature is `hypothesis` (unit unresolved) and disabled by default for new installations. The charge power stays `verified` (one app comparison).
- Correction: energy of the day (`todayEnergy`, Wh) is unverified (hypothesis) and disabled by default. The status "verified" in 0.3.0b3 was wrong: the app's daily balance was not reproduced.
- Model: "SolarFlow 800 Pro2", matching the device name in Home Assistant (was "SolarFlow 800 Pro").
- Entities removed from the entity registry are created again at the next update, as long as the device delivers their value. Before, they came back only after a restart.
- The sensor platform sets `PARALLEL_UPDATES = 0`.
- Shared access: the last successful list of shared devices is kept for at most 3600 seconds (`SHARED_CACHE_MAX_S`). During the 10-minute wait, the shared part is not requested.
- Errors are isolated per device: an API error or unexpected data for one device does not stop the other devices from updating.
- A rejected sign-in stops the live MQTT feed.
- Dependency and connection: new dependency `paho-mqtt` 2.1.0. The integration opens an outgoing TCP connection to the cloud's MQTT broker on port 1883, without TLS. The IoT class is now `cloud_push` (was `cloud_polling`).
- Documentation: statements about the app session and the terms of use are marked as observations or as not checked. `info.md` has security notes. The password rule in `CONTRIBUTING.md` matches the code.

## [0.4.1] - 2026-12-10

Installable through HACS without enabling beta versions. Same functionality as 0.4.0-beta.1.

- Release is published as a regular release, so HACS offers it by default.
- Shared-access (guest) setup verified live with the guest account; the main account entry was replaced.

## [0.4.0-beta.1] - unreleased

Guest and family access, protection against duplicate devices, a repair issue for new sign-in, the full account name in the title, and project quality tooling.

- Devices shared with an account are found through the home system (guest and family access). Own and shared devices are merged by device id.
- A repair issue appears when a new sign-in is needed. Fixing it opens the sign-in.
- Adding an account whose devices are already set up through another entry is refused with a clear message.
- The entry title shows the full account name. Existing entries are updated on the next start.
- Project quality: lint and format checks, release workflow, community documents, issue templates.

## [0.3.0b3] - unreleased

- Correction: the battery flow direction is not validated. The v0.3.0b2 swap was reverted; both battery flows are named neutrally (flow A, flow B). Entity IDs are unchanged.
- Fix: the grid input entity is named "AC total input power", as in the app.
- Fix: energy of the day is in Wh (verified against the app).
- The entry title shows the full account name.

## [0.3.0b2] - unreleased

- Fix: battery charge and discharge were swapped. `outputPackPower` is charging, `packInputPower` discharging. Battery power is positive while charging. Entity IDs are unchanged, names updated.

## [0.3.0b1] - 2026-12-10

Complete use of the SolarFlow cloud data. All entities that existed before keep their IDs.

- New entities: PV3 and PV4 power (the cloud reports four PV inputs; `pvNum` = 4), number of PV inputs, battery charge and discharge power, AC, DC and inverter output, second off-grid outlet, maximum charge and discharge power, energy of the day, remaining output time, battery voltage, highest and lowest cell voltage, battery firmware, and state and fault codes.
- Every field of the SolarFlow payload is either mapped or listed with a reason in `mapping.py`. A test enforces this, so new cloud fields are noticed.
- Documented in `docs/entity-catalog.md`.

## [0.2.0b1] - 2026-12-10

Rewrite for current Home Assistant practice.

- The client uses Home Assistant's shared aiohttp session with a timeout per request. This fixes setup hanging when name resolution or the network stalls.
- Setup, re-authentication and reconfiguration (Settings, Devices and services, Zendure Cloud, Reconfigure) with clear error messages.
- Devices appear in the device registry with their model. Entities use translation keys and entity categories. New devices are added while Home Assistant runs.
- Diagnostics download with credentials and device identifiers redacted.
- Unique IDs are now device based. Entities of earlier pre-release builds are not migrated; set the integration up again if you tested 0.1.0b1.

- Licence: Apache License 2.0 (`LICENSE`), with a disclaimer and trademark note in the README.
- Brand icon: own neutral lightning symbol in `custom_components/zendure_cloud/brand/` (no manufacturer logo).
- Sign-in during setup and polling now stop after a time limit (65 s setup, 30 s per request) instead of waiting indefinitely. Setup shows "could not reach the Zendure cloud" and the log names the stage that stalled.

## [0.1.0b1] - 2026-12-10

First beta.

- Config flow: account, password and app public key. Checks the key, the sign-in and the device list before saving.
- Reauthentication when the password changes.
- Device discovery for Smart Meter D0 and SolarFlow 800 Pro devices.
- 21 sensors with an `evidence_status` attribute (`verified`, `derived`, `hypothesis`). Unverified power flows are disabled by default.
- Polling every 60 seconds with one session per account.
- Read-only: no write or control requests.
- Tests: client library (crypto, mapping, API error paths, MQTT parser) and Home Assistant integration tests (config flow, setup, disabled hypotheses, reauthentication).
- Known limits: the daily reset of the meter's daily counters is not yet observed. PV, battery, grid and home values are not validated.
