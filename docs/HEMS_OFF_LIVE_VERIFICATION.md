# HEMS-off live verification — 2026-12-16

> **Historical evidence:** This page records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only.

> English primary version: [HEMS_OFF_LIVE_VERIFICATION.md](HEMS_OFF_LIVE_VERIFICATION.md) · Deutsche Fassung: [HEMS_OFF_LIVE_VERIFICATION.de.md](HEMS_OFF_LIVE_VERIFICATION.de.md)

## Result

Live HAOS verification with **Add to HEMS disabled** is positive:

- Before the fix: 44 of 44 SolarFlow entities were `unavailable`.
- After the fix and a final Core restart: 42 of 44 SolarFlow entities were available and had live values.
- The two remaining unavailable entities are the MQTT-only sensors:
  - output power, MQTT
  - charge power, MQTT

Smart Meter D0 entities remained available throughout.

## Root cause

The Zendure account/device discovery list omits a previously known SolarFlow when HEMS is disabled in the app. The integration used that discovery list as the only source of supported device IDs and therefore skipped the read-only SolarFlow detail endpoint.

The direct detail endpoint continued to work. It returned the complete SolarFlow payload with HEMS off; the HTTP/detail values were not lost.

## Fix

The coordinator now:

1. Keeps known supported device references in memory.
2. Recovers existing supported devices from the Home Assistant device registry after reload or restart.
3. Merges them with live cloud-list devices.
4. Polls the direct read-only detail endpoint by device ID even if discovery omits the device.
5. Keeps the existing 120-second hold behavior for detail failures.

No settings, MQTT publish operations or device control operations were added.

## Evidence

- HAOS snapshot before the live change: backup `451eb2c5`.
- Live snapshot with HEMS off, before final sync: 44 SolarFlow unavailable, 9 meter entities available.
- Live diagnosis after reload: the known SolarFlow ID and Smart Meter ID were both present in direct polling.
- Live diagnosis: the SolarFlow detail payload contained the mapped measurement fields (SOC, power, voltage, pack data and PV/grid/home fields).
- Final live result: `sf_soc_percent=9.0 %`, pack voltage `46.1 V`, Smart Meter power `447 W`.
- HEMS binary-sensor live verification after the final Core restart: `binary_sensor.solarflow_800_pro2_hems_aktiv` exists on the SolarFlow device and is `off` while Add to HEMS is disabled. Unique ID: `535577_sf_hems_active`.
- HEMS re-enabled verification on 2026-12-16 at 10:05:14 CET: the same entity switched to `on` after Zendure sent the MQTT `properties/energy` heartbeat. The strict implementation uses only that heartbeat for 60 seconds and does not use `hemsShareFlag` as a permanent fallback.

## Verification

- Pure client tests: `124 passed`.
- Ruff: passed.
- Live HAOS: HEMS off, final Core restart, 42 of 44 SolarFlow entities available.
- Remaining status: two MQTT-only entities unavailable; this is expected unless the MQTT broker/feed supplies their live values.
