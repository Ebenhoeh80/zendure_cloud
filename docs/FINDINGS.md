# Findings: what the Zendure cloud data shows

> **Historical evidence:** This page records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only. Update 2026-12-31: `sf_output_power_w` and `sf_charge_power_w` are restored from HTTPS detail fields (`outputPower`/`chargePower`) as disabled-by-default `hypothesis` diagnostic sensors, and the read-only HEMS limits (`chargeLimit`, `dischargeLimit`, `currentLimit`) are exposed on a separate HEMS device.

> English primary version: this page · Deutsche Fassung: [FINDINGS.de.md](FINDINGS.de.md) · Version française: [FINDINGS.fr.md](FINDINGS.fr.md) · Versión en español: [FINDINGS.es.md](FINDINGS.es.md)

Status: 2026-12-11. Measurements are from 2026-12-10 unless a date is given. They come from one installation: one SolarFlow 800 Pro2 and one Smart Meter D0. Related: [ENGINEERING.md](ENGINEERING.md), [API.md](API.md), [entity-catalog.md](entity-catalog.md), [CHANGELOG.md](../CHANGELOG.md).

This page records what the integration's data from the Zendure cloud shows, how we know it, and what is still open. Each field carries the same status as in the integration (`evidence_status`). Section 3 defines the statuses.

> **Warning.** Nothing on this page is calibrated. Do not use `hypothesis` values in automations.

## 1. Summary

| Area | Level | Basis in short |
|---|---|---|
| Battery charging (`outputPackPower`) | Sure (`verified`) | One app reading of 11 W while charging. Nine other projects agree on the direction. |
| Battery discharging (`packInputPower`) | Probable (`derived`) | Seven other projects agree on the direction. One measured event with 799 W. No app comparison. |
| Net battery power (sum) | Open (`hypothesis`) | Sign convention not confirmed. |
| State of charge, minimum and target | Probable (`derived`) | Scale of 0.1 % consistent with the data. No app comparison documented. |
| Battery voltage (`totalVol`) | Probable (`derived`) | Scale of 0.01 V. Consistent with the cell values and the voltage drop during the discharge event. |
| Output to home (`outputHomePower`) | Sure (`verified`) | One approximate comparison on 2026-12-11 around 09:15: app 202 W, direct HA entity 203 W. Not total consumption or battery power alone. |
| Smart meter integral | Probable (`derived`) | Integral over about 10 minutes is within -5 % of the energy counter. |
| PV input count (`pvNum`) | Probable (`derived`) | Constant 4 in all readings. No other source names the key. |
| PV1 and PV3 power | Sure (`verified`) | One app comparison on 2026-12-11 at 09:12 (110 vs 111 W; 125 vs 126 W). Section 17. |
| PV2 and PV4 power | Probable (`derived`), at 0 W only | One app reading on 2026-12-11 (time not recorded) showed 0 W, the integration 0 W. Not yet compared at a non-zero value. Section 17. |
| PV total power (`solarInputPower`) | Sure (`verified`) | One approximately simultaneous comparison: app 266 W, direct HA entity 270 W on 2026-12-11 around 09:15; recorder 09:15:10. Section 17. |
| Pack temperature (`pack.maxTemp`) | Probable (`derived`) | Unit plausible from the local offset formula. Not app-confirmed. |
| Energy of the day (`todayEnergy`) | Open (`hypothesis`) | Matches one app value. Constant during a discharge. App daily balance not reproduced. |
| Remaining output time (`remainOutTime`) | Open (`hypothesis`) | Unit (minutes) named only by other projects. |
| SolarFlow AC input (`gridInputPower`) | Probable (`derived`) | One charging phase on 2026-12-11 around 16:38:20: 1000 W versus ~999.7 W at the measuring plug. No app comparison; other modes remain open. |
| AC/DC outputs | Open (`hypothesis`) | Zero in the earlier readings. |
| Off-grid outlet (`gridOffPower`) | Probable (`derived`) | The device has one off-grid outlet and an app daily total of 179.51 Wh on 2026-12-10. No power comparison has been made. See section 7. |
| Limits and tariff (4 settings) | Sure (`verified`) | Same values in the app and in the cloud on 2026-12-10. |
| Export switch "off" | Probable (`derived`) | Cloud values fit "off". The switch was not tested. |
| Model name | Probable (`derived`) | Taken from the device name. The payload has no model field. |
| Status codes (`packState`) | Open (`hypothesis`) | Code 2 matches discharging in the observations. Code 1 also occurs at rest. Code 0 not observed. See section 13. |
| Polling intervals 10, 30 and 60 s | Measured | All answers HTTP 200. No throttling seen. Freshness of the values not established. See section 14. |
| Battery energy totals (calculated) | Probable (`derived`) | Integrated from the battery power between polls. An estimate with sampling error. See section 15. |

## 2. Method

### Sources

| Source | Used for |
|---|---|
| Cloud HTTP, read-only | Device details, one request per minute (the same interval as the integration) |
| Cloud MQTT, read-only | Live energy messages of the SolarFlow and live meter reports. The integration only subscribes. |
| Public projects and documents | Field names, units, scaling and sign conventions (list below) |
| App readings by the account holder | Daily balance and settings, noted by hand with date and approximate time |
| Static analysis of the Zendure app | Not used as evidence in this document |

Public projects and documents:

| Project | Used for |
|---|---|
| [Zendure/developer-device-data-report](https://github.com/Zendure/developer-device-data-report) | Official cloud MQTT documentation: field names and units |
| [Zendure/Zendure-HA](https://github.com/Zendure/Zendure-HA) | Official Home Assistant integration: field mapping and sign of the net value |
| [PHPGangsta/zendure-exporter](https://github.com/PHPGangsta/zendure-exporter) | Property list (a copy of a vendor document dated 2026-01-04) and metric specification |
| [epicRE/zendure_ble](https://github.com/epicRE/zendure_ble) | Protocol documentation: field meanings and scaling |
| [Gielz1986/Zendure-HA-zenSDK](https://github.com/Gielz1986/Zendure-HA-zenSDK) | Home Assistant package: field scaling |
| [nograx/ioBroker.zendure-solarflow](https://github.com/nograx/ioBroker.zendure-solarflow) | ioBroker adapter: field names, scaling and control values |
| [arselzer/solarflow-homeassistant](https://github.com/arselzer/solarflow-homeassistant) | Home Assistant configuration for the 800 Pro: field meanings. One claim is discussed in section 11. |
| [JVmaisGpeur/ha-zendure-solarflow-local](https://github.com/JVmaisGpeur/ha-zendure-solarflow-local) | Home Assistant sensors: field meanings and scaling |
| [Schwippser/Solarflow-mqtt-HA](https://github.com/Schwippser/Solarflow-mqtt-HA) | MQTT configuration: field names and scaling |
| [windsurf/hassio-zendure-restapi](https://github.com/windsurf/hassio-zendure-restapi) | REST integration: field names |
| [Utini2000/Zendure-Solarflow-Local-HomeAssistant](https://github.com/Utini2000/Zendure-Solarflow-Local-HomeAssistant) | Changelog and configuration for the 800 Pro |
| [reinhard-brandstaedter/solarflow](https://github.com/reinhard-brandstaedter/solarflow) | Control script: meaning of the battery fields |
| [frankherchet/zendure-mqtt-hacs-integration](https://github.com/frankherchet/zendure-mqtt-hacs-integration) | MQTT integration: field names |
| [jknofe/zendure-mqtt-viewer](https://github.com/jknofe/zendure-mqtt-viewer) | MQTT viewer: field meanings |

Several of these sources describe the same field names for other products or firmware versions. Their meaning is transferred to the cloud field name. This transfer is a risk. Section 11 lists where it conflicts.

### Limits

- The measurements come from one installation and mostly from one day in December.
- All measurements are read-only. Nothing was written or controlled.
- In the earlier measurement windows no charging was observed, neither from PV surplus nor from the grid. One later natural charging phase supports the AC input interpretation (section 7); the charging direction also rests on one app value.
- There was no sunshine in the windows, so all PV values were zero.
- There was one discharge event: about 27 seconds of output at 800 W.
- App readings were taken by hand. Their times are approximate.

## 3. Status legend

| Status | Meaning | Created enabled |
|---|---|---|
| `verified` | Compared with the value the app shows, or several independent measurements agree. | yes |
| `derived` | Follows from the structure of the data or from a consistent calculation. No direct app comparison. | yes |
| `hypothesis` | Not checked, or the evidence contradicts it. | no |

A statement without a source in this document is marked **unverified**.

## 4. Battery flows

Two cloud fields describe the power flow between the device and the battery. Here we call them flow A (`outputPackPower`) and flow B (`packInputPower`). The official cloud documentation names them "output to pack power" and "pack input power". Read literally, flow A is power going into the pack (charging) and flow B is power coming from the pack (discharging). The documentation does not state the direction explicitly.

| Quantity | Field | Status | Basis |
|---|---|---|---|
| Charging power | `outputPackPower` (flow A) | verified | One app reading of 11 W while charging (time not recorded). A snapshot on 2026-12-10 at about 12:07 also read 11 W in this field. Nine other projects agree on the direction. |
| Discharging power | `packInputPower` (flow B) | derived | Seven other projects agree on the direction. On 2026-12-10 at about 15:23 one sample showed 799 W in this field. At the same time the battery voltage fell from 47.7 V to 46.0 V and the meter's grid draw fell by about 1.4 kW. No app comparison. |
| Net battery power | `outputPackPower` minus `packInputPower` | hypothesis | Positive while charging. The sign is not confirmed. Another integration uses the opposite sign (section 11). |

> **Warning.** The discharge direction is not confirmed against the app. In the same minute the state of charge rose from 10 % to 11 %. The discharge moved only about 5.7 Wh, too little to show in 1 % steps. The data neither confirms nor refutes the direction on this point. Flow A read 0 W during the discharge, which is what the charging reading predicts.

### Earlier statements

Earlier versions of the integration stated the battery direction more than once. The changes are recorded in [CHANGELOG.md](../CHANGELOG.md).

| Version | Statement | Outcome |
|---|---|---|
| 0.3.0b2 | Flows swapped: `outputPackPower` charging, `packInputPower` discharging | Stated without an app comparison. |
| 0.3.0b3 | Swap withdrawn. Direction "not validated". Both flows named neutrally (flow A, flow B). | The earlier statement was retracted. |
| 0.5.0 | `outputPackPower` charging (verified), `packInputPower` discharging (derived) | Current status, as in the table above. |

The changelog of 0.3.0b2 stated "flow A = charging" without an app comparison. Version 0.3.0b3 withdrew that statement. Version 0.5.0 restored the charging direction on the basis of one app value and external sources. The discharge direction stays weaker. The older changelog entries are not rewritten.

## 5. Daily totals and app comparison

The app shows daily totals for the battery input and output, the input and output of the home, and other values. The cloud has `todayEnergy` (in Wh) and a set of `...Cycle` fields.

**App readings (noted by hand, not exported):**

| Reading | Date and time | Battery input (Wh) | Battery output (Wh) | Input PC, app label (Wh) | Output to home (Wh) | Off-grid outlet (Wh) | Grid and rooftop PV input (Wh) |
|---|---|---|---|---|---|---|---|
| A | earlier, preliminary; time not recorded | 239 | 77 | - | - | - | - |
| B | 2026-12-10, about 16:30 | 249.09 | 144.35 | 0.57 | 140.35 | 179.51 | 413.96 |

**Cloud values at the time of reading B** (one snapshot at 16:29:42): `todayEnergy` 0.57 Wh, all `...Cycle` fields 0, battery flows 0 W.

- `todayEnergy` matches the app's "Input PC" value of reading B (0.57 Wh). That is one matching value. During the 10-minute measurement window, which included the discharge of about 5.7 Wh, `todayEnergy` stayed at 0.57 Wh. So it does not follow the battery flow. It may follow one input only. Status: `hypothesis`.
- The `...Cycle` fields were 0 while the app showed positive daily totals. This speaks against them being the daily totals. It is one snapshot, so it is not conclusive. Status: `hypothesis`.
- No cloud field reproduces the app's daily totals so far. The integration therefore does not use the cycle fields as totals.

**Continuous recording:** a recording of the cloud fields at one-minute intervals was started on 2026-12-10 at 16:30. When this page was written it had not run for 60 minutes, so it has not been evaluated yet.

## 6. PV inputs

A measuring smart plug was reported to be connected at the SolarFlow Schuko connector. The physical connection direction and whether the system is in off-grid mode are not established.

| Field | Named in the cloud documentation | Integration | Status | Basis |
|---|---|---|---|---|
| `pvNum` | no | number of PV inputs | derived | 4 in every reading. No other source names the key. |
| `solarInputPower` | yes, "solar input power" (total) | PV total power | verified | One approximate comparison: app 266 W, direct HA entity 270 W on 2026-12-11 around 09:15; recorder 09:15:10. Section 17. |
| `solarPower1`, `solarPower2` | yes, "Solar1 / Solar2 input power" | not mapped, listed as unclear | hypothesis | Named in the cloud documentation. Zero in all readings. |
| `pvPower1`, `pvPower3` | no | one entity per input | verified | One app comparison on 2026-12-11 at 09:12 (section 17). |
| `pvPower2`, `pvPower4` | no | one entity per input | derived at 0 W | Named by one other project only. No source links them to `solarPower1` to `solarPower4`. Compared with the app at 0 W only, one reading on 2026-12-11 (section 17). Not yet compared at a non-zero value. |
| `solarPower3`, `solarPower4` | no | not mapped | hypothesis | Named in property lists of other projects. |

> **Warning.** The integration maps `pvPower1` to `pvPower4`, whose names come from one other project. The cloud documentation instead names `solarPower1` and `solarPower2`, which are not mapped. The app comparison matched `pvPower1` and `pvPower3` at one reading, and `pvPower2` and `pvPower4` at 0 W only. Further non-zero comparisons remain necessary, particularly for PV2 and PV4. The total power comparison does not establish equality with the channels.

In an earlier snapshot `solarInputPower` read 11 W while all four `pvPower` fields read 0; this remains unresolved (section 11). On 2026-12-11 the total power was separately compared directly with the app, and PV1 and PV3 were compared at daylight. PV2 and PV4 matched at 0 W only (section 17).

## 7. Grid, off-grid and home output

| Field | Meaning | Status | Basis |
|---|---|---|---|
| `outputHomePower` | output to the home, not total consumption or battery power alone | verified | One approximate comparison on 2026-12-11 around 09:15: app 202 W and direct HA entity 203 W. This does not confirm grid import/export direction. An earlier sample of 799 W at 15:23:39 followed a live output of 800 W ending 25 s earlier. |
| `outputLimit`, `inverseMaxPower` | output limit and maximum inverter power | derived | Same meaning in the cloud documentation and in other projects. Both 800 W, matching the discharge limit (section 9). |
| `gridInputPower` (`sf_grid_input_w`) | SolarFlow AC input, not grid export or total household grid draw | derived | One natural charging phase on 2026-12-11 around 16:38:20: 1000 W; measuring plug ~999.7 W, battery charge power 1000 W, output to home and off-grid 0 W each, D0 power rising from ~158 to ~1179 W. User confirmed the plug measures the SolarFlow Schuko connection. The plug reports positive power in both directions. No app comparison or validation of other modes. Enabled by default for new installations; existing registry entries keep their setting. |
| `gridOffPower` | output at the off-grid outlet | derived | User confirmation: the device has one off-grid outlet. App daily total 179.51 Wh on 2026-12-10. The entity shows power; the app value is a daily energy total, so a power comparison is still open. |
| `gridOffPower2` | second off-grid output | not present on this device | The device has one off-grid outlet only (user confirmation). The field is always 0. Not mapped. |
| `acOutputPower`, `dcOutputPower` | AC and DC output | hypothesis | The cloud documentation lists them for other models. Zero in all readings. |
| `invOutputPower` | inverter output | hypothesis | One other project only. Assignment unclear. |
| `chargeAvailPower`, `dischargeAvailPower` | available charge and discharge power | hypothesis | Appears only in test data of one other project. Not compared. |

**Smart meter integral (2026-12-10, 15:14 to 15:25).** Eleven samples of the meter's total power, taken one minute apart and integrated with the trapezoidal rule, give 2255 Wh. The meter's energy counter rose by 2141 Wh over the same 603 seconds. The difference is -5 %. The one-minute sampling is coarse for the 1.4 kW change during the discharge, which may explain part of the difference. Status: `derived`.

## 8. Other fields

| Field | Meaning | Status | Basis and notes |
|---|---|---|---|
| `electricLevel` | state of charge | derived | Battery state of charge in percent. The cloud documentation and other projects agree on the meaning. Consistent with the voltage in the measurements. No app comparison documented (section 11). |
| `socSet` | target charge state | derived | Raw value in 0.1 % steps (1000 = 100 %), constant in all readings. Four other projects use the same scale. |
| `minSoc` | minimum state of charge | derived | Raw value in 0.1 % steps (100 = 10 %), constant. The discharge event ran between 10 % and 11 %, so the value did not stop it. Whether it is a hard limit is not tested. |
| `totalVol` | battery voltage | derived | 0.01 V steps (cloud documentation and three other projects). 47.70 V in the snapshot, 46.0 V at the lowest point of the discharge event, 47.5 V after recovery. |
| `pack.maxTemp` | battery temperature | derived | Unit plausible from the local offset formula. Not app-confirmed (see below). |
| `remainOutTime` | remaining output time | hypothesis | Other projects give minutes. Not checked against the cloud or the app. 59940 is a placeholder for "no estimate". Values seen in the window: 16, 35, 645, 1290 and 59940, changing without a visible reason. |
| `todayEnergy` | energy of the day (Wh) | hypothesis | See section 5. |
| `chargePower` (live) | live charge power | hypothesis | One spike of 1084 W for 3 s with no change in the battery fields. Integral 0.90 Wh over 10 minutes. Not identified. |
| `outputPower` (live) | live output power | hypothesis | One event of 800 W for about 27 s, matching the output to home. Integral 5.66 Wh. Kept as hypothesis (section 12). |
| `packState` | battery state code | hypothesis | Cloud documentation: 0 standby, 1 input, 2 output. The observations do not support 1 as a single meaning (1 also occurs at rest), see section 13. For 2, consistent with section 4. Not compared with the app. |
| `gridState` | grid connection state | hypothesis | Named as connection state. The mapping of 1 to "connected" is only indirect. |
| `faultLevel` | fault severity | hypothesis | One source names it. Levels unknown. Zero in all readings. |
| `mode`, `chargeMode`, `LCNState` | not mapped | hypothesis | Seen in the MQTT messages, not in the test fixture. Constant in the window (0, 0, 1). Meaning unknown. |
| `acMode` | not mapped (configuration) | hypothesis | Constant 2 in the window. Meaning unknown. |
| `hyperTmp` | not mapped | hypothesis | Other projects read a temperature in 0.1 K steps. The cloud documentation does not list the field. |
| `batcur` | not mapped | hypothesis | No source defines the sign. Once the sign is known, it could serve as an independent check of the flow direction. |

### Pack temperature

Three readings of the same raw value are in circulation:

| Source | Formula | Raw value 284.1 becomes |
|---|---|---|
| Official cloud documentation | value in Kelvin | 10.95 °C |
| Other projects (eight references) | (value - 2731) / 10 °C, raw unit 0.1 K | -244.7 °C |
| The integration | value / 10 °C, no offset | 28.41 °C |

The integration's test uses 284.1 and expects 28.41 °C. The sources do not decide which reading is right. The cloud sends decimals (284.1), while the other projects use integers, which makes the transfer questionable.

> **Warning.** Do not read the pack temperature as °C until it has been compared with the app at a known temperature. The integration marks it `hypothesis` since 0.5.0. This page does not support that status for the unit (section 11).

## 9. Settings: app and cloud

On 2026-12-10 at about 16:31, the settings shown in the app were compared by hand with the cloud values. The settings were only read, not changed.

| App setting | Cloud field | Cloud value | Result |
|---|---|---|---|
| Maximum discharge limit, 800 W | `dischargeLimit` | 800 | matches (`verified`) |
| Maximum charge limit, 1200 W | `chargeLimit` | 1200 | matches (`verified`) |
| Maximum current, 63 A | `currentLimit` | 63 | matches (`verified`) |
| Fixed tariff, 0.30 € per kWh | `fixPrice` | 0.3 | matches (`verified`) |
| Surplus energy export: off | `energyExport`, `exportLimit` | 2 and 0 | probably off (`derived`). Not switched. |

- Since 2026-12-31, the read-only integration exposes `chargeLimit`, `dischargeLimit` and `currentLimit` as sensors on a separate HEMS device; it still does not write these settings.
- On the device, `outputLimit` and `inverseMaxPower` are both 800 W, matching the discharge limit.
- **Warning:** the device's `inputLimit` is 0. It is not the charge limit. The charge limit is `chargeLimit`.

## 10. Model name

The integration names the device **SolarFlow 800 Pro2**. The name is a fixed constant. The device name shown in Home Assistant comes from the cloud. The test payload has no model field, so the model is not confirmed by a field. One other project calls its device "SolarFlow 800 Pro" (without the 2) and states that it tested only that model. Status: `derived` from the device name.

## 11. Contradictions and how they are handled

| # | Topic | What the sources say | Handling |
|---|---|---|---|
| 1 | Battery direction history | 0.3.0b2 swapped the flows. 0.3.0b3 withdrew this. 0.5.0 restored the charging direction. | Resolved as in section 4. The discharge direction stays `derived`. |
| 2 | Claimed verified swap | One other project states that the two battery fields are swapped on this model and that it verified this. Its own configuration comments use the official names. | Not accepted as evidence. If the swap were real, the direction in section 4 would be wrong. An app comparison decides. |
| 3 | Sign of the net value | One other integration uses positive for discharging. This integration uses positive for charging. | This page uses the integration's sign. Check the sign before comparing values. |
| 4 | Pack temperature unit | Three readings (section 8). | Open. An app comparison is needed. |
| 5 | Status of the state-of-charge fields | The integration and the entity catalog call `electricLevel`, `minSoc` and `socSet` verified against the app. No app comparison of these fields is documented. | Resolved in 0.5.0: the integration now rates them `derived`, as this page does. |
| 6 | PV field names | The cloud documentation names `solarPower1` and `solarPower2`. The integration maps `pvPower1` to `pvPower4` (one other project) and lists `solarPower1` and `solarPower2` as unclear. | Partly resolved: `pvPower1` and `pvPower3` by the comparison of 2026-12-11 (section 17, one reading each); `pvPower2` and `pvPower4` at 0 W only. Open: non-zero values for all four inputs, and the mapping of `solarPower1` and `solarPower2`. |
| 7 | Status of the meter values | The integration rates the meter values `verified`. This page has an integral check (-5 %), but no documented app comparison of the meter values. | Resolved in 0.5.0: the integration now rates the meter values `derived`, as the integral check suggests. |
| 8 | Energy of the day | Earlier versions rated it `verified`. Corrected in 0.5.0. The entity key contains "kWh", but the unit is Wh. | `hypothesis`. Keys are not renamed, because that would change entity IDs. |
| 9 | Flow A during the discharge | Flow A read 0 W during the discharge event. | Not a contradiction. The charging reading predicts 0 W during a discharge. |
| 10 | Single charging value | The 11 W reading came with a voltage drop of 0.10 V in the same snapshot. The time of the app reading is not recorded. | Kept `verified` under the rule (one app comparison). Weak until more charging data exists. |
| 11 | PV in one snapshot | `solarInputPower` read 11 W while all `pvPower` fields read 0. | Not resolved. |
| 12 | State of charge during the discharge | The state of charge rose by one step in the minute of the event. | Open. One step is coarser than the energy of the event (section 4). |

## 12. Open items

Tests that change how the device operates are carried out by the owner of the system and need their explicit approval. Everything else is read-only.

| Item | Condition for the test | Status |
|---|---|---|
| Charging direction and value | Charge from PV surplus or from the grid. Read the app's charge value at the start and at the end. Record `outputPackPower`, `electricLevel` and `todayEnergy`. | One natural AC charging phase observed (section 7); the planned app comparison and PV-surplus charging remain open. |
| Discharge with a known load | Switch on a known consumer with a known wattage while the battery supplies it. Read the app and the cloud at the same time. | One event only. |
| Sign of the net battery value | Follows from the two tests above. | Open. |
| PV inputs | Daylight. Read `solarInputPower`, `pvPower1` to `pvPower4`, `solarPower1` and `solarPower2`, and the app's value for each input at the same time. | `pvPower1` and `pvPower3` compared once on 2026-12-11 (section 17). `pvPower2` and `pvPower4` compared at 0 W only. Open. |
| PV2 and PV4 at non-zero values | Daylight. Read the app's value and the integration's value for `pvPower2` and `pvPower4` at the same time, with a value above 0 W. | Not yet compared. |
| Pack temperature unit | Two readings at known temperatures, compared with the app. | Open. |
| Energy of the day | Reproduce the app's daily balance in Wh over a defined window. Check whether `todayEnergy` follows any input. | Not reproduced. |
| Remaining output time | Compare with the app's display during a discharge. Confirm the unit. | Open. |
| Off-grid outlet | Off-grid load with a known wattage. | User-confirmed; device has one outlet. |
| Live values `outputPower` and `chargePower` | Compare with the app during charge and discharge events. | Hypotheses. |
| Export switch | Not part of these tests. Only with the explicit approval of the owner. | Not switched. |
| Continuous recording | Evaluate after at least 60 minutes: changes per field and their times, aggregated only. | Running. Not yet evaluated. |

## 13. Status codes

`packState` (battery), `gridState` (grid connection) and `faultLevel` (fault severity) are hypotheses. They are created disabled, in the diagnostic category.

| Field and code | Observation | Verdict |
|---|---|---|
| `packState` 0 | Not observed. | Open. Meaning not established. The cloud documentation names it "standby". |
| `packState` 1 | Seen while charging and at rest. | The documentation names it "input". One meaning does not fit both cases, so 1 is not read as "charging". |
| `packState` 2 | Matches discharging reliably in the observations. | Consistent with the discharge direction in section 4. Not compared with the app, so the status stays `hypothesis`. |
| `gridState`, `faultLevel` | No new observations in this release. | Unchanged, see section 8. |

The value is shown unchanged as a number. A text label would be an interpretation that the data does not support yet.

## 14. Polling intervals

The cloud poll interval was set to 10, 30 and 60 seconds. Each setting ran for 5 minutes, and all answers were successful.

| Interval | Requests in 5 minutes | HTTP status | Median response time |
|---|---|---|---|
| 10 s | 30 | 200 in all | 203 ms |
| 30 s | 10 | 200 in all | 140 ms |
| 60 s | 5 | 200 in all | 145 ms |

- No throttling was observed.
- The test shows that the cloud answers at all three intervals. It does not show that the values are fresher at shorter intervals. **Freshness is not established.** The update rate of the cloud is not known from this test.
- Source: the maintainer's test notes. The raw data are not in the repository, and the test date is not recorded. Treat the figures as preliminary until the aggregated data are published.

## 15. Energy totals

- `sf_pack_charge_total_kwh` and `sf_pack_discharge_total_kwh` are integrated from the battery power: charging from flow A (`outputPackPower`), discharging from flow B (`packInputPower`). The integration uses the trapezoidal rule between two consecutive polls. A gap longer than 180 seconds is not integrated, because the power in between is unknown.
- `sf_pv_total_kwh` is the sum of the four PV channels (`pvPower1` to `pvPower4`, exposed as `sf_pv1_power_w` to `sf_pv4_power_w`), integrated over the poll interval. It does not use `solarInputPower`. Status `derived`; enabled by default. Channels 2 and 4 are not yet compared at a non-zero value.
- The cloud provides no energy counter for the battery or the PV. The totals are therefore estimates, and the sampling error of the poll interval remains.
- The meter check in section 7 gives -5 % for the same kind of integration over 603 seconds with one-minute samples. The battery totals have no comparison with the app or with a counter, so their error is not measured.
- Status: calculated battery energy totals and PV energy total are `derived`. Open for PV energy: comparison with the app's daily totals and non-zero values of channels 2 and 4.

## 16. Reproducibility

**In the repository.** `custom_components/zendure_cloud/client/mapping.py` holds the mapping and the status of every field. `tests/test_mapping.py` fails when a cloud field is neither mapped nor listed with a reason. `tests/fixtures/snapshot.json` is one test payload. [entity-catalog.md](entity-catalog.md) lists which field becomes which entity, and why others do not.

**Not in the repository.** The recording and evaluation scripts are not published, because they need the account. They do three things: sample the cloud detail once a minute and store the time and the values, record the MQTT energy messages with their time stamps, and compute changes per field and integrals. The steps below describe the method so that it can be repeated.

**Steps.**

1. Read only. No write requests. Use only the detail request and the passive MQTT subscription.
2. Sample the device detail once a minute, the same interval as the integration. Store the time stamp and the fields of sections 4, 6, 7 and 8.
3. Record the MQTT energy messages with their time stamps. In the window of 2026-12-10 there were about seven per minute.
4. Note the app's values at the start and at the end of a window, with date, time and the app's labels. Do not record account names.
5. Evaluate: changes per field and their times. Power integrals (trapezoidal rule for the samples, sample-and-hold for the MQTT messages). Compare the energy totals with the meter's energy counter.
6. Publish only aggregated results. No raw dumps with identifiers.

**Limits.** A one-minute sample cannot time events shorter than a minute. The timing of short events comes only from the MQTT messages.

## 17. Verification against the app

On 2026-12-11 the values shown in the app were noted by hand and compared with the values of the integration. Each row gives the time of the app reading, the app value, the integration value and the deviation (integration minus app). The status is the one the integration assigns to the field.

| Field | Time of reading | App | Integration | Deviation | Status |
|---|---|---|---|---|---|
| PV1 power (`pvPower1`) | 2026-12-11, 09:12 | 110 W | 111 W | +1 W | verified |
| PV3 power (`pvPower3`) | 2026-12-11, 09:12 | 125 W | 126 W | +1 W | verified |
| PV2 power (`pvPower2`) | 2026-12-11, time not recorded | 0 W | 0 W | 0 W | derived |
| PV4 power (`pvPower4`) | 2026-12-11, time not recorded | 0 W | 0 W | 0 W | derived |
| PV1 power (`pvPower1`) | 2026-12-11, 09:15 | not read | 136 W | not compared | see 09:12 |
| PV3 power (`pvPower3`) | 2026-12-11, 09:15 | not read | 134 W | not compared | see 09:12 |
| PV total power (`solarInputPower`, `sf_pv_power_w`) | 2026-12-11, about 09:15 | 266 W | 270 W (direct HA entity; recorder 09:15:10) | +4 W | verified |
| Battery charge power (`outputPackPower`) | 2026-12-11, 09:15 | 64 W | 67 W | +3 W | verified |
| Output to home (`outputHomePower`, `sf_home_power_w`) | 2026-12-11, about 09:15 | 202 W | 203 W (direct HA entity) | +1 W | verified |
| Grid draw today, sum of the meter circuits (`meter_energy_today_kwh`) | 2026-12-11, 09:21 | 29.03 kWh | 29.03 kWh | 0 kWh | derived |
| Input PC, energy of the day (`todayEnergy`) | 2026-12-10, 16:30 | 0.57 Wh | 0.57 Wh | 0 Wh | hypothesis |

**Notes on the table.**

- The app values were read by hand at slightly different times. The times are approximate.
- PV2 and PV4: the app and the integration both showed 0 W (reading of 2026-12-11, time not recorded). The comparison covers 0 W only. A comparison at a non-zero value is still open.
- Around 09:15 the direct HA total power entity sourced from `solarInputPower` separately showed 270 W, recorded at 09:15:10, versus the app's approximately simultaneous 266 W. PV1 and PV3 also showed 136 W and 134 W, summing to 270 W; that sum is not the basis for the direct-field comparison and does not establish equality with the channels. Their app values at 09:15 were not read, so the channel comparison rests on the 09:12 reading.
- The app shows a grid feed-in of 2.8 kWh. The feed-in counter of the meter (`meter_export_today_kwh`) shows 0 kWh. The two do not match. Open.
- The app also shows a day value of 29.18 kWh grid consumption. It was not compared directly.

**Method.** A momentary value is compared with an approximately simultaneous app reading. Daily totals are integrated from the statistics (hourly means) since 00:00, once the hours are closed. The comparison of the daily totals is still open.

**Explicitly open.** PV2 and PV4 at non-zero values: not yet compared. Daily solar energy, battery energy charged and discharged, output to home and the off-grid outlet. The app values for the off-grid outlet are 60.05 Wh, 29.93 Wh, 16.5 Wh, 32.89 Wh and 115.17 Wh. None of them has been compared with the integration.

**Limits.** One reading per field is not a test of stability. The PV verification rests on one reading per field. PV2 and PV4 were compared at 0 W only.
