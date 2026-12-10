# Entity catalog: SolarFlow 800 Pro

> Deutsche Fassung: [entity-catalog.de.md](entity-catalog.de.md)

This page explains which fields of the Zendure cloud answer for the SolarFlow 800 Pro become entities, and why the others do not. The authoritative mapping is in `custom_components/zendure_cloud/client/mapping.py`. A test (`tests/test_mapping.py`, class `FieldCoverageTest`) fails if a new cloud field appears that is neither mapped nor listed with a reason.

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

## Not mapped, with the reason

| Group | Fields (examples) | Reason |
|---|---|---|
| Cycle averages | `solarInputPowerCycle`, `packInputPowerCycle`, `gridInputPowerCycle` | Averages; the instantaneous values are used |
| Configuration | `smartMode`, `acMode`, `socLimit`, `panelNums`, `acCoupling` | Settings, not measurements |
| Identifiers and metadata | `productType`, `bindId`, `clusterId`, `version`, `isDeleted` | Identifiers or counters |
| Timestamps | `createTime`, `updateTime` | Not used yet |
| Duplicates | pack `socLevel` (same as `electricLevel`), pack `softVersion` (firmware as a number, same as the string `version`) | Same information |
| Unclear | `solarPower1`, `solarPower2`, `energyPower`, `outputPower`, `chargePower`, `outputInversePower`, `hyperTmp` | Meaning not established; zero or without information in the tests |
| Text fields | names, serial numbers, network data | Not measurements; never stored as entities |

Serial numbers, device keys and network addresses are never exposed as entities.

## Open points

- The values of the PV inputs, the battery power and the output fields must be compared with the app during daylight and while the battery charges and discharges.
- The live MQTT report may carry further fields that the HTTP detail does not. It is not used yet.
