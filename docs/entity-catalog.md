# Entity catalog: SolarFlow 800 Pro2

> English primary version: this page · Deutsche Fassung: [entity-catalog.de.md](entity-catalog.de.md) · Version française: [entity-catalog.fr.md](entity-catalog.fr.md) · Versión en español: [entity-catalog.es.md](entity-catalog.es.md)

This page explains which fields of the Zendure cloud answer for the SolarFlow 800 Pro2 become entities, and why the others do not. The authoritative mapping is in `custom_components/zendure_cloud/client/mapping.py`. A test (`tests/test_mapping.py`, class `FieldCoverageTest`) fails if a new cloud field appears that is neither mapped nor listed with a reason. Live values from the MQTT broker have their own section below.

## Status values

| Status | Meaning | Created enabled |
|---|---|---|
| `verified` | Compared with the value shown in the Zendure app | yes |
| `derived` | Follows from the payload structure or a consistent measurement | yes |
| `hypothesis` | Plausible from the field name or label, not validated | no |

Entity names do not carry a status marker. The evidence status remains visible in the `evidence_status` attribute; names are display names only and entity keys and unique IDs do not change.

## Photovoltaic inputs

The cloud reports four PV inputs (`pvNum` = 4) with the fields `pvPower1` to `pvPower4`, and the total `solarInputPower`. All of them are entities. On 2026-12-11, PV1 (`sf_pv1_power_w`) and PV3 (`sf_pv3_power_w`) matched the app's display at one reading. They are verified and enabled by default. PV2 (`sf_pv2_power_w`) and PV4 (`sf_pv4_power_w`) matched the app at 0 W on 2026-12-11; they are `derived`, enabled by default, but field identity is only confirmed at non-zero values not yet. PV total power `solarInputPower` (`sf_pv_power_w`) is verified from one approximately simultaneous comparison on 2026-12-11 around 09:15: app 266 W, direct Home Assistant entity 270 W (recorder at 09:15:10). It is enabled by default for new installations; existing registry entries keep their setting. It is not used for the PV energy total, which integrates PV1–PV4. Details: [FINDINGS.md](FINDINGS.md), section 17.

## Battery

- State of charge and limits: `electricLevel`, `minSoc`, `socSet` (derived: consistent with the battery voltage and the limits; not yet compared with the app).
- Temperature: `maxTemp` of the battery pack (`derived`: unit plausible from the local offset formula, not app-confirmed).
- Voltage: `totalVol` of the pack in 0.01 V (derived; consistent with the cell voltages `maxVol` and `minVol`, which are also 0.01 V).
- Charge and discharge: flow A (`outputPackPower`) is the charging power and flow B (`packInputPower`) the discharging power. External projects agree on this direction; the cloud documentation names the fields without a direction. The app showed 11 W while charging, which matches flow A. The one measured discharge event matched flow B (799 W with a voltage drop), but the state of charge rose in the same minute and flow A read 0 W there. The discharge direction is therefore supported, but **not fully confirmed yet**.
- `sf_battery_power_w` is flow A minus flow B: positive while charging, negative while discharging. This is the opposite sign of the battery value in the Zendure Home Assistant integration.
- Firmware: the pack's `version` string (derived).
- Per-pack measurements: for each reported pack 1–8, the integration maps SOC, power, current, state and heat state to `sf_pack<n>_<soc_percent|power_w|current_a|state|heat_state>`. Pack serial numbers are never exposed.
- Per-pack entities: when `packDataList` contains a pack, the integration adds `sf_pack1_*`, `sf_pack2_*`, and so on for packs 1–8. Available fields are SOC, power, signed current, state and heating state. Pack serial numbers are never used as entity IDs or names.

## Output, grid and limits

`outputHomePower` (`sf_home_power_w`, "Output to home") is verified against one approximate comparison on 2026-12-11 around 09:15: app 202 W and direct Home Assistant entity 203 W. It is output to the home, not total consumption or battery power alone; grid import/export direction is not confirmed by this. An earlier event showed 799 W, matching the MQTT output. The off-grid outlet `gridOffPower` (entity "Off-grid outlet") is `derived`: the device has one off-grid outlet and an app daily-energy reading exists, but no power comparison has been made. `gridOffPower2` is not present on this device and is not mapped. `gridInputPower` (`sf_grid_input_w`) is `derived`: one natural charging phase on 2026-12-11 around 16:38:20 showed 1000 W versus ~999.7 W at a measuring plug. It is the SolarFlow AC input, not grid export or total household grid draw; the plug displays positive values in both directions. No app comparison or validation of other modes. Enabled by default for new installations; existing registry entries keep their setting. The other output fields (`acOutputPower`, `dcOutputPower`, `invOutputPower`) and the available powers (`chargeAvailPower`, `dischargeAvailPower`) are hypotheses. `outputLimit` and `inverseMaxPower` are derived.

## Energy and time

- `todayEnergy`: energy of the day in Wh (hypothesis, not verified). The value stayed at 0.57 Wh during a 10-minute discharge and does not match the app's daily balance (239 Wh in, 77 Wh out). The entity is disabled by default. Earlier versions of this page listed it as verified; that was wrong.
- `remainOutTime`: remaining output time, unit minutes assumed (hypothesis). The value 59940 (999 hours) is a placeholder for "no estimate" and is shown as unavailable.
- `remainInputTime`: remaining input/charging time, unit minutes assumed (hypothesis). The value 59940 (999 hours) is a placeholder for "no estimate" and is shown as unavailable.
- `packNum`: number of battery packs reported by the cloud (derived; no pack serials are exposed as entities).

- `sf_pack_charge_total_kwh` (Battery charged total (calculated)) and `sf_pack_discharge_total_kwh` (Battery discharged total (calculated)): energy integrated from the battery power between two polls (trapezoidal rule). Gaps longer than 180 seconds are not integrated. Derived; enabled by default. The cloud has no energy counter for the battery, so these are estimates.
- `sf_pv_total_kwh` (PV energy total (calculated)): sum of the four PV channels (`sf_pv1_power_w` to `sf_pv4_power_w`), integrated over the poll interval. `derived`; enabled by default; not a diagnostic entity. Open: comparison with the app's daily totals.

## States and faults

`packState`, `gridState`, `faultLevel`: state codes, meaning not established (hypotheses, diagnostic category). Observations and verdicts: [FINDINGS.md](FINDINGS.md), section 13.

## Live values over MQTT

The MQTT broker of the cloud sends live messages for the smart meter and the SolarFlow. The integration only subscribes to them and never publishes. The mapping is in `map_mqtt_report` and `map_mqtt_energy` in `mapping.py`.

| Message | Entity | Status | Created enabled |
|---|---|---|---|
| Smart meter report | `meter_power_w`, `meter_energy_total_kwh`, `meter_phase1_w` to `meter_phase3_w` | as the polled values (`derived`) | yes. No new entities. |
| SolarFlow properties/energy | SOC, SOC limits, PV, battery charge/discharge, AC/grid input, home/off-grid output, output limit and remaining times | derived or hypothesis according to the field | existing entities only; no new entity for an unknown field |
| SolarFlow pack data | pack temperature, total voltage, maximum/minimum cell voltage and battery firmware | derived | existing entities only when a pack payload is present |
| SolarFlow HEMS | `sf_hems_active` binary sensor; active for 60 seconds after a `properties/energy` MQTT report | derived | yes |
| SolarFlow energy | `sf_output_power_w` (MQTT field `outputPower`) | hypothesis | no |
| SolarFlow energy | `sf_charge_power_w` (MQTT field `chargePower`) | hypothesis | no |

- The smart meter entities are the same entities as the polled ones. A live value replaces the polled value while it is no more than 120 seconds old.
- The two SolarFlow entities are created when the first live message arrives, not at setup. They have no polled value. After 120 seconds without a live message they show "unavailable".
- The direction of both values is **not validated yet**.
- The HTTP detail does not map `outputPower` and `chargePower`. They appear here only, from the MQTT energy message.
- Additional live fields are mapped as overlays only. HTTP polling remains the complete source, and MQTT does not create values for fields that are absent or malformed.
- A top-level `packData` list is passed from the MQTT message. The first pack supplies temperature, total voltage, maximum/minimum cell voltage and firmware where a recognized field is present.
- `sf_hems_active` is a binary sensor on one device for each supported SolarFlow. It is on when the cloud MQTT `properties/energy` heartbeat has arrived within the last 60 seconds. After 60 seconds without that heartbeat it is off. This is a HEMS activity signal derived from the MQTT heartbeat, not a HEMS write or control command.

## Not mapped, with the reason

| Group | Fields (examples) | Reason |
|---|---|---|
| Cycle averages | `solarInputPowerCycle`, `packInputPowerCycle`, `gridInputPowerCycle` | Averages; the instantaneous values are used |
| Configuration | `smartMode`, `acMode`, `socLimit`, `panelNums`, `acCoupling` | Settings, not measurements |
| Identifiers and metadata | `productType`, `bindId`, `clusterId`, `version`, `isDeleted` | Identifiers or counters |
| Timestamps | `createTime`, `updateTime` | Not used yet |
| Duplicates | pack `socLevel` (same as `electricLevel`), pack `softVersion` (firmware as a number, same as the string `version`) | Same information |
| Unclear | `solarPower1`, `solarPower2`, `energyPower`, `outputInversePower`, `hyperTmp` | Meaning not established; zero or without information in the tests |
| Not present on this device | `gridOffPower2` | Device has one off-grid outlet only; field always 0 |
| Text fields | names, serial numbers, network data | Not measurements; never stored as entities |

`outputPower` and `chargePower` are not mapped from the HTTP detail. The MQTT energy message with the same field names feeds the two live entities above.

Serial numbers, device keys and network addresses are never exposed as entities.

## Entity IDs that do not match the name

Some entity IDs were created with an earlier name and were not changed when the names were corrected. The integration assigns values by the unique ID (device and field key), not by the entity ID. The entity IDs stay unchanged so that automations and dashboards do not break.

| Entity ID ends with | Current name | Key | Note |
|---|---|---|---|
| `akku_ladeleistung` | Battery discharge power | `sf_pack_input_power_w` | The ID says charge; the field measures discharge. |
| `akku_entladeleistung` | Battery charge power | `sf_pack_output_power_w` | The ID says discharge; the field measures charge. |
| `netzeinspeisung` | AC total input power | `sf_grid_input_w` | The ID suggests grid feed-in; the observed field is SolarFlow AC input, not export or total household grid draw. |

The cause is early naming. Renaming changed the display names only (see [CHANGELOG.md](../CHANGELOG.md), 0.3.0b2 and 0.3.0b3).

## Verification against the app

On 2026-12-11 the values of the entities below were compared with the app (input PC on 2026-12-10). The method, the notes and the open points are in [FINDINGS.md](FINDINGS.md), section 17.

| Entity (key) | Time of reading | App | Integration | Deviation | Status |
|---|---|---|---|---|---|
| PV1 power (`sf_pv1_power_w`) | 09:12 | 110 W | 111 W | +1 W | verified |
| PV3 power (`sf_pv3_power_w`) | 09:12 | 125 W | 126 W | +1 W | verified |
| PV2 power (`sf_pv2_power_w`) | 2026-12-11, time not recorded | 0 W | 0 W | 0 W | derived |
| PV4 power (`sf_pv4_power_w`) | 2026-12-11, time not recorded | 0 W | 0 W | 0 W | derived |
| PV total power (`sf_pv_power_w`) | about 09:15 | 266 W | 270 W (direct entity; recorder 09:15:10) | +4 W | verified |
| Battery charge power (`sf_pack_output_power_w`) | 09:15 | 64 W | 67 W | +3 W | verified |
| Output to home (`sf_home_power_w`) | about 09:15 | 202 W | 203 W (direct HA entity) | +1 W | verified |
| Grid draw today (`meter_energy_today_kwh`) | 09:21 | 29.03 kWh | 29.03 kWh | 0 kWh | derived |
| Input PC, energy of the day (`sf_today_energy_kwh`) | 2026-12-10, 16:30 | 0.57 Wh | 0.57 Wh | 0 Wh | hypothesis |

## Open points

- PV2 and PV4 at non-zero values: not yet compared. Further comparisons of PV total power, battery power and output fields are needed. The earlier snapshot of 11 W in `solarInputPower` with PV1–PV4 at 0 W remains unresolved; the 09:15 match does not establish equality with the channels. Daily totals are not compared yet (see [FINDINGS.md](FINDINGS.md), section 17).
- The direction of the live values `sf_output_power_w` and `sf_charge_power_w` must be compared with the app.
- `sf_output_power_w`: one measured event (800 W) points to output to the house. The status stays `hypothesis` for now, because changing it to `derived` would also enable the entity by default. That is a separate decision.
- Discharge direction: confirm with a discharge under a known load while the state of charge is recorded.
- `todayEnergy`: reproduce the app's daily balance in Wh.
- The MQTT messages may carry fields that are not used yet. Only the fields listed above are used.
