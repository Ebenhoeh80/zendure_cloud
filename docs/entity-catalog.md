# Entity catalog: SolarFlow 800 Pro

> Deutsche Fassung: [entity-catalog.de.md](entity-catalog.de.md)

This page explains which fields of the Zendure cloud answer for the SolarFlow 800 Pro become entities, and why the others do not. The authoritative mapping is in `custom_components/zendure_cloud/client/mapping.py`. A test (`tests/test_mapping.py`, class `FieldCoverageTest`) fails if a new cloud field appears that is neither mapped nor listed with a reason. Live values from the MQTT broker have their own section below.

## Status values

| Status | Meaning | Created enabled |
|---|---|---|
| `verified` | Compared with the value shown in the Zendure app | yes |
| `derived` | Follows from the payload structure or a consistent measurement | yes |
| `hypothesis` | Plausible from the field name or label, not validated | no (diagnostic category) |

## Photovoltaic inputs

The cloud reports four PV inputs (`pvNum` = 4) with the fields `pvPower1` to `pvPower4`, and the total `solarInputPower`. All of them are entities now. Their values were zero in the last test, so the channel assignment is not validated.

## Battery

- State of charge and limits: `electricLevel`, `minSoc`, `socSet` (verified against the app).
- Temperature: `maxTemp` of the battery pack (derived).
- Voltage: `totalVol` of the pack in 0.01 V (derived; consistent with the cell voltages `maxVol` and `minVol`, which are also 0.01 V).
- Charge and discharge: the direction of the two battery fields is **not validated yet**. The entities are named neutrally (flow A = `outputPackPower`, flow B = `packInputPower`). The app's daily view labels charge as "Eingang" and discharge as "Ausgang", but the live view and the cloud values did not agree at every moment checked.
- Firmware: the pack's `version` string (derived).

## Output, grid and limits

Output and grid fields (`outputHomePower`, `gridInputPower`, `gridOffPower`, `gridOffPower2`, `acOutputPower`, `dcOutputPower`, `invOutputPower`) and the available powers (`chargeAvailPower`, `dischargeAvailPower`) are hypotheses. `outputLimit` and `inverseMaxPower` are derived.

## Energy and time

- `todayEnergy`: energy of the day in Wh, confirmed by the app's daily view (verified).
- `remainOutTime`: remaining output time, unit minutes assumed (hypothesis). The value 59940 (999 hours) is a placeholder for "no estimate" and is shown as unavailable.

## States and faults

`packState`, `gridState`, `faultLevel`: state codes, meaning not established (hypotheses, diagnostic category).

## Live values over MQTT

The MQTT broker of the cloud sends live messages for the smart meter and the SolarFlow. The integration only subscribes to them and never publishes. The mapping is in `map_mqtt_report` and `map_mqtt_energy` in `mapping.py`.

| Message | Entity | Status | Created enabled |
|---|---|---|---|
| Smart meter report | `meter_power_w`, `meter_energy_total_kwh`, `meter_phase1_w` to `meter_phase3_w` | as the polled values (`verified`, `derived`) | yes. No new entities. |
| SolarFlow energy | `sf_output_power_w` (MQTT field `outputPower`) | hypothesis | no |
| SolarFlow energy | `sf_charge_power_w` (MQTT field `chargePower`) | hypothesis | no |

- The smart meter entities are the same entities as the polled ones. A live value replaces the polled value while it is no more than 120 seconds old.
- The two SolarFlow entities are created when the first live message arrives, not at setup. They have no polled value. After 120 seconds without a live message they show "unavailable".
- The direction of both values is **not validated yet**.
- The HTTP detail does not map `outputPower` and `chargePower`. They appear here only, from the MQTT energy message.

## Not mapped, with the reason

| Group | Fields (examples) | Reason |
|---|---|---|
| Cycle averages | `solarInputPowerCycle`, `packInputPowerCycle`, `gridInputPowerCycle` | Averages; the instantaneous values are used |
| Configuration | `smartMode`, `acMode`, `socLimit`, `panelNums`, `acCoupling` | Settings, not measurements |
| Identifiers and metadata | `productType`, `bindId`, `clusterId`, `version`, `isDeleted` | Identifiers or counters |
| Timestamps | `createTime`, `updateTime` | Not used yet |
| Duplicates | pack `socLevel` (same as `electricLevel`), pack `softVersion` (firmware as a number, same as the string `version`) | Same information |
| Unclear | `solarPower1`, `solarPower2`, `energyPower`, `outputInversePower`, `hyperTmp` | Meaning not established; zero or without information in the tests |
| Text fields | names, serial numbers, network data | Not measurements; never stored as entities |

`outputPower` and `chargePower` are not mapped from the HTTP detail. The MQTT energy message with the same field names feeds the two live entities above.

Serial numbers, device keys and network addresses are never exposed as entities.

## Open points

- The values of the PV inputs, the battery power and the output fields must be compared with the app during daylight and while the battery charges and discharges.
- The direction of the live values `sf_output_power_w` and `sf_charge_power_w` must be compared with the app.
- The MQTT messages may carry fields that are not used yet. Only the fields listed above are used.
