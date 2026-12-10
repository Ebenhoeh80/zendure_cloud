# Changelog

> Deutsche Fassung: [CHANGELOG.de.md](CHANGELOG.de.md)

## Unreleased

- Licence: Apache License 2.0 (`LICENSE`), with a disclaimer and trademark note in the README.
- Brand icon: own neutral lightning symbol in `custom_components/zendure_cloud/brand/` (no manufacturer logo).
- Sign-in during setup and polling now stop after a time limit (90 s setup, 120 s polling) instead of waiting indefinitely. Setup shows "could not reach the Zendure cloud" and the log names the stage that stalled.

## 0.1.0b1 - 2026-12-10

First beta.

- Config flow: account, password and app public key. Checks the key, the sign-in and the device list before saving.
- Reauthentication when the password changes.
- Device discovery for Smart Meter D0 and SolarFlow 800 Pro devices.
- 21 sensors with an `evidence_status` attribute (`verified`, `derived`, `hypothesis`). Unverified power flows are disabled by default.
- Polling every 60 seconds with one session per account.
- Read-only: no write or control requests.
- Tests: client library (crypto, mapping, API error paths, MQTT parser) and Home Assistant integration tests (config flow, setup, disabled hypotheses, reauthentication).
- Known limits: the daily reset of the meter's daily counters is not yet observed. PV, battery, grid and home values are not validated.
