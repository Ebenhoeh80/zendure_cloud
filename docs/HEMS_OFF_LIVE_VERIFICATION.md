# HEMS-off live verification

> English primary version: [HEMS_OFF_LIVE_VERIFICATION.md](HEMS_OFF_LIVE_VERIFICATION.md) · Deutsche Fassung: [HEMS_OFF_LIVE_VERIFICATION.de.md](HEMS_OFF_LIVE_VERIFICATION.de.md)

This page keeps two dated live verifications separate. The 2026-12-16 entry is historical evidence from the MQTT era; the 2027-01-01 entry re-verifies the released HTTPS-only integration.

## Live re-verification — 2027-01-01 (v2.1.0, HTTPS only)

### Setup and change

- Live HAOS instance with Home Assistant Core 2026.12.4 and integration `zendure_cloud` v2.1.0 from HACS (`installed_version` and `available_version` both `v2.1.0`, `pending_upgrade: false`; manifest version `2.1.0`, `iot_class: cloud_polling`).
- The owner disabled the HEMS switch for the device in the original Zendure app. This app-side change is a user report; the Home Assistant result was verified by read-only live readbacks at 2026-12-31 10:43 CET and again at 2027-01-01 01:31 CET. No direct cloud login and no write request were made for this re-verification.

### Result

- Config entry state `loaded`; health `ok`; diagnostics `issues: []` and `last_update_success: true`.
- All 55 Zendure Cloud entities were available in both readbacks: 0 were `unavailable` or `unknown`, and no entity was disabled in the entity list.
- HEMS device: the three read-only sensors stayed available with `hems_charge_limit_w = 1200 W`, `hems_discharge_limit_w = 800 W` and `hems_current_limit_a = 63 A` (`evidence_status: verified`). The state timestamps stayed at 2026-12-31 10:34 CET because the values did not change, while `last_reported` was refreshed in the later readback at 2027-01-01 01:31 CET. Because the coordinator hold limit is at most 120 s, more than 14 hours of continuous availability with refreshed reports show that `hems/system/detail` polling continued to succeed; these were not stale held values.
- SolarFlow 800 Pro2 and Smart Meter D0 remained available. SolarFlow battery power and meter power changed between the two readbacks and their state reports were refreshed at 2027-01-01 01:31 CET.
- `hems/system/list` and `hems/system/detail` continued to supply the HEMS limit values while the per-device HEMS switch was disabled. The account/home-system discovery gap and the device-registry fallback for SolarFlow still apply, as described in the historical section and [API.md](API.md#8-shared-access).
- System log: 0 `zendure` entries. Error log: 0 matched Zendure issues in the window 2026-12-31 15:00 CET to 2027-01-01 01:31 CET. The earlier 10:44 CET check showed only the standard `homeassistant.loader` warning for custom integrations.
- The HEMS binary sensor `sf_hems_active` is still absent; this remains intentional because no HTTPS equivalent has been confirmed. The restored `sf_output_power_w` and `sf_charge_power_w` hypothesis sensors were available with `0.0` and `hypothesis`.

### Scope and limits

- Read-only only: the integration still calls no write endpoint and offers no control service. Possible future SolarFlow write candidates are reviewed in [CONTROL_SCOPE.md](CONTROL_SCOPE.md); no write test was run.
- Evidence levels: the HA-side availability, values, diagnostics, manifest/HACS versions and logs above are live-verified. The app toggle itself is user-reported. Cloud endpoint behavior is inferred from the coordinator code plus the live readback, not from a direct API capture.

## Historical verification — 2026-12-16

> **Historical evidence:** This section records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only.

### Result

Live HAOS verification with **Add to HEMS disabled** is positive:

- Before the fix: 44 of 44 SolarFlow entities were `unavailable`.
- After the fix and a final Core restart: 42 of 44 SolarFlow entities were available and had live values.
- The two remaining unavailable entities are the MQTT-only sensors:
  - output power, MQTT
  - charge power, MQTT

Smart Meter D0 entities remained available throughout.

### Root cause

The Zendure account/device discovery list omits a previously known SolarFlow when HEMS is disabled in the app. The integration used that discovery list as the only source of supported device IDs and therefore skipped the read-only SolarFlow detail endpoint.

The direct detail endpoint continued to work. It returned the complete SolarFlow payload with HEMS off; the HTTP/detail values were not lost.

### Fix

The coordinator now:

1. Keeps known supported device references in memory.
2. Recovers existing supported devices from the Home Assistant device registry after reload or restart.
3. Merges them with live cloud-list devices.
4. Polls the direct read-only detail endpoint by device ID even if discovery omits the device.
5. Keeps the existing 120-second hold behavior for detail failures.

No settings, MQTT publish operations or device control operations were added.

### Evidence

- HAOS snapshot before the live change: backup `451eb2c5`.
- Live snapshot with HEMS off, before final sync: 44 SolarFlow unavailable, 9 meter entities available.
- Live diagnosis after reload: the known SolarFlow ID and Smart Meter ID were both present in direct polling.
- Live diagnosis: the SolarFlow detail payload contained the mapped measurement fields (SOC, power, voltage, pack data and PV/grid/home fields).
- Final live result: `sf_soc_percent=9.0 %`, pack voltage `46.1 V`, Smart Meter power `447 W`.
- HEMS binary-sensor live verification after the final Core restart: `binary_sensor.solarflow_800_pro2_hems_aktiv` exists on the SolarFlow device and is `off` while Add to HEMS is disabled. Unique ID: `535577_sf_hems_active`.
- HEMS re-enabled verification on 2026-12-16 at 10:05:14 CET: the same entity switched to `on` after Zendure sent the MQTT `properties/energy` heartbeat. The strict implementation uses only that heartbeat for 60 seconds and does not use `hemsShareFlag` as a permanent fallback.

### Verification

- Pure client tests: `124 passed`.
- Ruff: passed.
- Live HAOS: HEMS off, final Core restart, 42 of 44 SolarFlow entities available.
- Remaining status: two MQTT-only entities unavailable; this is expected unless the MQTT broker/feed supplies their live values.
