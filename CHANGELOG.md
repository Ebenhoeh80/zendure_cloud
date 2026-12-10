# Changelog

> Deutsche Fassung: [CHANGELOG.de.md](CHANGELOG.de.md)

## [Unreleased]

- Live values over the MQTT broker of the Zendure cloud for the smart meter and the SolarFlow, between the polls every 60 seconds. Read-only: the integration only subscribes and never publishes.
- Shared access (guest or family) through the home system: the shared part is optional. If it fails, the own devices keep working and a warning is logged without values or IDs. Setup with a guest account was checked against a live Home Assistant instance.
- Fix: the setup message for "no devices found" no longer says that guest access is not supported. It asks to check the access to the system.
- Fix: the repair for a new sign-in is removed when its config entry is removed.
- Robustness: unexpected answers from the cloud (for example a list or a number where an object is expected) are reported as API errors instead of stopping the update.
- Shared access: a failure is logged once as information, not on every poll, and the shared part is retried after 10 minutes. The own devices keep updating every 60 seconds.
- A device whose cloud detail request fails keeps its last values for at most 120 seconds. After that its entities show "unavailable" instead of old values.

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
