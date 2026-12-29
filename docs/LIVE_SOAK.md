# Live HAOS soak — 2026-12-16

> **Historical evidence:** This page records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only.

## Scope

The repeatable live-soak script verifies HAOS reload, HEMS heartbeat continuity, MQTT stale-state behavior and entity availability over repeated cycles.

## Method

Run:

```powershell
. <redacted>
$env:ZENDURE_ENTRY_ID = "<config-entry-id>"
$env:ZENDURE_SOAK_CYCLES = "12"
$env:ZENDURE_SOAK_INTERVAL_MS = "35000"
node tools/live_soak.mjs
```

The script:

- checks the HEMS binary sensor remains on while the live heartbeat advances;
- reloads the integration in selected cycles;
- verifies SolarFlow remains available after reload;
- rejects unexpected unavailable entities or a stopped heartbeat.

It is an equivalent repeatable soak, not a claim about a 14-day continuous run.

## Evidence to record

- HAOS host: <private-ip>
- HEMS was live-tested on and off.
- MQTT TLS 8883 was live-tested against the pinned Zendure EMQ RootCA chain.
- Plain TCP 1883 remains the compatibility mode and was reachable in the live environment.
- Every soak cycle should include timestamp, HEMS state, SOC, MQTT heartbeat timestamp and unavailable/unknown counts.

## 2026-12-16 live result

- 12 cycles completed successfully.
- HEMS was `on` in every cycle.
- The MQTT heartbeat advanced in every cycle.
- Reload cycles were executed in cycles 3, 7 and 10.
- SolarFlow availability remained at 44/45, with no unexpected unavailable entities; the single remaining unknown was an existing null-valued hypothesis field.
