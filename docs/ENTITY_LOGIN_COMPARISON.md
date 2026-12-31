# Entity-by-Entity Login Comparison: Password vs. Authorization Cloud Key

> **Historical evidence:** This page records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only. Update 2026-12-31: `sf_output_power_w` and `sf_charge_power_w` are restored from HTTPS detail fields (`outputPower`/`chargePower`) as disabled-by-default `hypothesis` diagnostic sensors, and the read-only HEMS limits (`chargeLimit`, `dischargeLimit`, `currentLimit`) are exposed on a separate HEMS device.

> English primary version: [ENTITY_LOGIN_COMPARISON.md](ENTITY_LOGIN_COMPARISON.md) · German: [ENTITY_LOGIN_COMPARISON.de.md](ENTITY_LOGIN_COMPARISON.de.md)

Status: **live-verified for the authorized test account; not a guarantee for every Zendure model or firmware**
Date: 2026-12-15
Scope: all 47 core sensor keys plus one-pack extension keys registered in `custom_components/zendure_cloud/sensor.py`
Credentials: authorized Bitwarden test item; no values or secrets are stored in this document.

## Read Before Use

The Authorization Cloud Key/App-Token is a separate credential for signed `/api/ha/deviceList` discovery and MQTT credentials. It is not the password-login `accessToken` and does not replace `Blade-Auth` for the existing HTTP detail endpoints.

The implementation now contains password-independent MQTT overlays for several HTTP fields. They are therefore usable for an MQTT payload regardless of how the broker credentials were obtained, but the integration still has no App-Token login/config-flow implementation.

Evidence labels in this document:

- **Password HTTP** — live-verified by the authorized password login, or source-verified in `client/api.py` and `client/mapping.py`.
- **Password MQTT** — live-verified broker message field or source-verified mapper.
- **App live discovery/MQTT** — live-verified against `/api/ha/deviceList` and the returned MQTT broker.
- **App raw feasible** — a public implementation/vendor source supports the field, but this integration does not map it today or the live test did not observe it.
- **App HTTP 401** — live-tested with the existing detail endpoints; the payload returned `code=401`.
- **No/live not proven** — not observed in the tested account or not validated for the current integration.

## Entity Matrix

| Entity key | Evidence/status | User/password: HTTP | User/password: MQTT | App-Token: HTTP | App-Token: MQTT / discovery result |
|---|---|---|---|---|---|
| `meter_power_w` | derived; enabled | Yes: `totalPower` from circuit detail | Yes: MQTT `properties.totalPower` | **No: bearer/detail rejected 401** | No meter was discovered in the live App-Token route. Public MQTT implementations may supply `totalPower`, but the live account did not prove a meter route. |
| `meter_phase1_w` | derived; enabled | Yes: `circuits[].gridPower`, circuit 1 | Yes: MQTT `circuits[].p`, `phase=1` | **No: 401** | No meter in live App-Token discovery; raw MQTT report could supply phase data on another account/model. |
| `meter_phase2_w` | derived; enabled | Yes: circuit 2 `gridPower` | Yes: MQTT circuit phase 2 | **No: 401** | No meter in live App-Token discovery; raw MQTT report could supply phase data. |
| `meter_phase3_w` | derived; enabled | Yes: circuit 3 `gridPower` | Yes: MQTT circuit phase 3 | **No: 401** | No meter in live App-Token discovery; raw MQTT report could supply phase data. |
| `meter_energy_total_kwh` | derived; enabled | Yes: `totalActiveEnergy / 1000` | Yes: MQTT `totalActiveEnergy` | **No: 401** | No meter in live route. Raw MQTT report possible, but current integration has no App-Token HTTP fallback and no live meter route. |
| `meter_export_total_kwh` | derived; enabled | Yes: `totalReverseEnergy / 1000` | No current MQTT mapper | **No: 401** | Not exposed by the live App-Token device route in this test. No current App-Token HTTP mapper. |
| `meter_energy_today_kwh` | derived; enabled | Yes: sum `circuits[].gridEnergy / 1000` | No current MQTT mapper | **No: 401** | No live App-Token meter route; not available from the current App-Token mapping. |
| `meter_export_today_kwh` | derived; enabled | Yes: sum `circuits[].reverseEnergy / 1000` | No current MQTT mapper | **No: 401** | No live App-Token meter route; not available from the current App-Token mapping. |
| `sf_soc_percent` | derived; enabled | Yes: `electricLevel` | No current MQTT field mapper, but public MQTT/native projects report `electricLevel` | **No: 401** | Not observed in live App-Token MQTT capture. Raw/public MQTT feasibility exists; current integration does not map it. |
| `sf_soc_min_percent` | derived; diagnostic; enabled | Yes: `minSoc / 10` | No current MQTT mapper | **No: 401** | Live App-Token MQTT observed raw `minSoc`; current integration does not map it to this entity. |
| `sf_soc_set_percent` | derived; diagnostic; enabled | Yes: `socSet / 10` | No current MQTT mapper | **No: 401** | Live App-Token MQTT observed raw `socSet`; current integration does not map it. |
| `sf_pack_temperature_c` | derived; enabled | Yes: maximum `packDataList[].maxTemp / 10` | No current MQTT mapper | **No: 401** | Live App-Token MQTT nested `packData[].maxTemp`; current integration does not map nested MQTT pack temperature. |
| `sf_output_limit_w` | derived; diagnostic; enabled | Yes: `outputLimit` | No current MQTT mapper | **No: 401** | Live App-Token MQTT observed raw `outputLimit`; current integration does not map it from MQTT. |
| `sf_inverse_max_power_w` | derived; diagnostic; enabled | Yes: `inverseMaxPower` | Public MQTT/native implementations can report it | **No: 401** | Not observed in live App-Token capture; current integration does not map it from MQTT. |
| `sf_pv_num` | derived; diagnostic; enabled | Yes: `pvNum` | No current MQTT mapper | **No: 401** | Not observed in live App-Token capture; no current MQTT mapper. |
| `sf_battery_firmware` | derived; diagnostic; enabled | Yes: `packDataList[].version` | Live/public pack data may expose `softVersion` rather than `version` | **No: 401** | Live App-Token nested `packData[].softVersion` was observed, but current mapping uses HTTP `pack.version`; no direct MQTT mapping. |
| `sf_pack_voltage_v` | derived; enabled | Yes: first pack `totalVol / 100` | Public MQTT/native pack data can expose it | **No: 401** | Live App-Token nested `packData[].totalVol`; current integration does not map it from MQTT. |
| `sf_cell_max_voltage_v` | derived; diagnostic; enabled | Yes: first pack `maxVol / 100` | Public MQTT/native pack data can expose it | **No: 401** | Live App-Token nested `packData[].maxVol`; current integration does not map it. |
| `sf_cell_min_voltage_v` | derived; diagnostic; enabled | Yes: first pack `minVol / 100` | Public MQTT/native pack data can expose it | **No: 401** | Live App-Token nested `packData[].minVol`; current integration does not map it. |
| `sf_pv_power_w` | verified; enabled | Yes: `solarInputPower` | No current SolarFlow MQTT mapper for total PV | **No: 401** | Live App-Token MQTT observed `solarInputPower`; current integration has no MQTT mapping for this entity. |
| `sf_pv1_power_w` | verified; diagnostic; enabled | Yes: `pvPower1` | Public MQTT/native implementations report `solarPower1`/channel fields | **No: 401** | Not directly observed in live App-Token capture; no current MQTT mapper for `pvPower1`. |
| `sf_pv2_power_w` | derived; diagnostic; enabled | Yes: `pvPower2` | Public MQTT/native implementations may report channel 2 | **No: 401** | Not observed in live App-Token capture; no current MQTT mapper. |
| `sf_pv3_power_w` | verified; diagnostic; enabled | Yes: `pvPower3` | Public MQTT/native implementations report per-channel values | **No: 401** | Live App-Token MQTT observed `solarPower3`; current integration does not map it to `sf_pv3_power_w`. |
| `sf_pv4_power_w` | derived; diagnostic; enabled | Yes: `pvPower4` | Public MQTT/native implementations may report channel 4 | **No: 401** | Not observed in live App-Token capture; no current MQTT mapper. |
| `sf_battery_power_w` | hypothesis; diagnostic; disabled | Yes: `outputPackPower - packInputPower` | No current MQTT calculation for both fields | **No: 401** | Live App-Token MQTT observed `outputPackPower`, but not `packInputPower`; current integration cannot calculate the net value reliably. |
| `sf_pack_input_power_w` | derived; diagnostic; enabled | Yes: `packInputPower` | No current MQTT mapper | **No: 401** | Not observed in live App-Token capture. Public MQTT/native implementations report it, but the current integration does not map it. |
| `sf_pack_output_power_w` | verified; diagnostic; enabled | Yes: `outputPackPower` | Public MQTT/native implementations report it | **No: 401** | Live App-Token MQTT observed `outputPackPower`; current integration has no mapper that maps this field to this entity. |
| `sf_grid_input_w` | derived; diagnostic; enabled | Yes: `gridInputPower` | Public MQTT/native implementations report grid/AC input | **No: 401** | Not observed in live App-Token capture; no current MQTT mapper. |
| `sf_home_power_w` | verified; diagnostic; enabled | Yes: `outputHomePower` | Public MQTT/native implementations report home output | **No: 401** | Not observed in live App-Token capture; no current MQTT mapper. |
| `sf_off_grid_w` | derived; diagnostic; enabled | Yes: `gridOffPower` | Public MQTT/native implementations report off-grid output | **No: 401** | Live App-Token MQTT observed `gridOffPower`; current integration does not map it from MQTT. |
| `sf_ac_output_power_w` | hypothesis; diagnostic; disabled | Yes: `acOutputPower` | No current MQTT mapper | **No: 401** | Not observed in live App-Token capture; no current MQTT mapper. |
| `sf_dc_output_power_w` | hypothesis; diagnostic; disabled | Yes: `dcOutputPower` | No current MQTT mapper | **No: 401** | Not observed; no current MQTT mapper. |
| `sf_inverter_output_power_w` | hypothesis; diagnostic; disabled | Yes: `invOutputPower` | No current MQTT mapper | **No: 401** | Not observed; no current MQTT mapper. |
| `sf_charge_available_w` | hypothesis; diagnostic; disabled | Yes: `chargeAvailPower` | No current MQTT mapper | **No: 401** | Not observed; no current MQTT mapper. |
| `sf_discharge_available_w` | hypothesis; diagnostic; disabled | Yes: `dischargeAvailPower` | No current MQTT mapper | **No: 401** | Not observed; no current MQTT mapper. |
| `sf_today_energy_kwh` | hypothesis; normal entity; disabled | Yes: `todayEnergy` | No current MQTT mapper | **No: 401** | Not observed; no current MQTT mapper. |
| `sf_pack_charge_total_kwh` | derived; enabled; calculated | Yes: integrated from `outputPackPower` over polling | No current MQTT total calculation | **No HTTP detail** | Live App-Token MQTT observed `outputPackPower`, but not enough paired charge/discharge fields and no current App-Token total calculation. Not live-complete. |
| `sf_pack_discharge_total_kwh` | derived; enabled; calculated | Yes: integrated from `packInputPower` over polling | No current MQTT total calculation | **No HTTP detail** | Live App-Token MQTT did not observe `packInputPower`; current integration cannot calculate it reliably. |
| `sf_pv_total_kwh` | derived; enabled; calculated | Yes: integrates PV1–PV4; four HTTP channel fields | No current MQTT calculation | **No HTTP detail** | Live App-Token MQTT observed total `solarInputPower` and channel 3 only; current integration calculates PV totals from PV1–PV4, not available completely. |
| `sf_remaining_output_min` | hypothesis; diagnostic; disabled | Yes: `remainOutTime`, 59940 means no estimate | Public MQTT/native implementations report rest time | **No: 401** | Not observed in live App-Token capture; no current MQTT mapper. |
| `sf_pack_state` | hypothesis; diagnostic; disabled | Yes: `packState` | Public MQTT/native implementations report pack state | **No: 401** | Not observed; no current MQTT mapper. |
| `sf_grid_state` | hypothesis; diagnostic; disabled | Yes: `gridState` | No current MQTT mapper | **No: 401** | Not observed; no current MQTT mapper. |
| `sf_fault_level` | hypothesis; diagnostic; disabled | Yes: `faultLevel` | No current MQTT mapper | **No: 401** | Not observed; no current MQTT mapper. |
| `sf_output_power_w` | hypothesis; diagnostic; disabled | Yes: `outputPower` from SolarFlow detail | Yes: MQTT `properties.outputPower` | **Yes: HTTPS `outputPower`; live value 0 while charging; historical MQTT raw field verified** | Restored on 2026-12-31 from HTTPS SolarFlow detail as a disabled-by-default hypothesis; live HTTPS stayed at 0 while the battery reported charging power. |
| `sf_charge_power_w` | hypothesis; diagnostic; disabled | Yes: `chargePower` from SolarFlow detail | Yes: MQTT `properties.chargePower` | **Yes: HTTPS `chargePower`; live value 0 while charging; historical MQTT raw field verified** | Restored on 2026-12-31 from HTTPS SolarFlow detail as a disabled-by-default hypothesis; live HTTPS stayed at 0 while the battery reported charging power. |

## Live Account Summary

| Login/transport | Live result |
|---|---|
| Password login | HTTP 200, `code=200`, `success=true`; session fields and IoT broker fields present. |
| Password own-device list | 2 devices live. |
| Password shared-device list | 1 system and 2 shared devices live. |
| Password meter detail | `code=200`, `data` present. |
| Password SolarFlow detail | `code=200`, `data` present. |
| Password MQTT | 5 MQTT messages captured; report/energy/other topics observed. `circuits`, `totalPower`, `totalActiveEnergy`, `chargePower`, `outputPower` and other fields observed. |
| App-Token discovery | HTTP 200, `code=200`, `success=true`; 1 device and MQTT credentials returned. |
| App-Token own/shared/detail bearer | Existing HTTP endpoints returned payload `code=401`. |
| App-Token MQTT | 10+ messages captured across 25 seconds; 2 topics/route types; nested `packData` and many properties observed. |
| App-Token meter discovery | No meter was discovered in the live account route. |
| App-Token MQTT nested pack data | `batcur`, `maxTemp`, `maxVol`, `minVol`, `packType`, `power`, `sn`, `socLevel`, `softVersion`, `state`, `totalVol` observed. |
| App-Token MQTT properties | `solarInputPower`, `solarPower3`, `outputPackPower`, `outputPower`, `chargePower`, `gridOffPower`, `minSoc`, `socSet`, `outputLimit`, `acMode`, `chargeMode`, `LCNState`, `BatVolt`, `isMaster` observed. |

## Clear Capabilities by Login Method

| Login method | Directly usable in the current integration | Not usable or incomplete |
|---|---|---|
| User/password | HTTP polling, HTTP detail entities, both password MQTT meter live fields and the two SolarFlow MQTT live entities | No incompatible item; some entities are hypotheses or derived and some evidence is incomplete. |
| App-Token | `/api/ha/deviceList`, device discovery and the same broker connection pattern; the password-independent MQTT overlay now mappable fields include SOC, SOC limits, PV, battery/pack, grid/home/off-grid and remaining-time values when present | Existing HTTP detail entities, meter export/today entities, most SolarFlow HTTP entities, Reauth/Reconfigure, complete guest/shared parity and 401-aware App-Token session lifecycle. The integration has no App-Token login/config flow, so this MQTT coverage is not operational through an App-Token entry. |

## Public Corroboration

- **ioBroker:** Cloud key plus local zenSDK and MQTT; public source maps SOC, PV, grid, home, battery, pack and energy values. <https://github.com/nograx/ioBroker.zendure-solarflow>
- **Gladys:** Cloud key, local zenSDK/HTTP and MQTT; maps battery charge/discharge, solar input, home output and calculated energy totals. <https://github.com/Terdious/gladys-zendure>
- **ZendureMonitor:** Cloud key `/api/ha/deviceList`, MQTT and local zenSDK; explicitly merges partial MQTT properties and supports pack data. <https://github.com/vincentlauriat/ZendureMonitor>
- **Zendure developer data report:** documents SolarFlow MQTT fields such as SOC, rest time, limits, solar, pack and home power. <https://github.com/Zendure/developer-device-data-report>
- **ZenSDK:** documents local `GET /properties/report` and `POST /properties/write`; this is an independent transport, not an App-Token HTTP-session equivalence. <https://github.com/Zendure/zenSDK>
- **Official Zendure-HA:** `/api/ha/deviceList` cloud-key path, signed request and MQTT credentials. <https://github.com/Zendure/Zendure-HA>

## Conclusion

- **Password/login is complete for the entities this integration implements:** it supplies a server `accessToken`, HTTP device/detail access, the HTTP fields for all mapped entities and the existing MQTT live overlays.
- **App-Token login is discovery/MQTT partial only:** live discovery and broker connection work, and raw MQTT fields exist, but the existing HTTP detail contract returns `401` and most HTTP-only entities cannot be reconstructed.
- **A complete entity-for-entity replacement is not verified and would require a new mapper/session contract.** It would need to distinguish raw MQTT fields, pack data, partial updates and HTTP-only fields rather than simply changing the login method.

## Optimized Autonomous Prompt

```text
ROLE
You are a senior Zendure integration engineer and evidence auditor.

MISSION
Produce an entity-by-entity comparison of every sensor/entity key in the Zendure Cloud integration for the user/password login method and the Authorization Cloud Key/App-Token method. Verify against local source, authorized live API/MQTT tests and independent public projects.

RULES
- Distinguish public RSA app key, Authorization Cloud Key, password accessToken, MQTT credentials and device tokens.
- Never output, log or commit credentials, account names, serial numbers or private paths.
- Mark every row as live-verified, source-verified, static, public corroboration or unverified.
- Do not turn a possible MQTT field into a guaranteed entity; verify the current mapper and live capture.
- Do not call HTTP-only fields available merely because discovery/MQTT works.
- Preserve password compatibility and make no public changes.

METHOD
1. Read project instructions, branch state and working tree.
2. Extract every registered sensor key and entity name from sensor.py.
3. Trace every key to mapping.py, MQTT mapping, coordinator energy calculation or live MQTT handling.
4. Use authorized Bitwarden credentials only for redacted live tests.
5. Compare password login, own/shared/guest discovery, HTTP details and MQTT fields.
6. Test App-Token discovery, HTTP bearer/detail calls and MQTT broker fields separately.
7. Compare independent public projects for corroboration, with source links and commit/status where available.
8. Produce one table row per entity with Password HTTP, Password MQTT, App-Token HTTP, App-Token MQTT and an explicit verdict.
9. Run Secret-pattern, Markdown, Ruff and test checks.
10. Update the English primary document and complete German counterpart; cross-link the roadmap and evidence documents.

STOP CONDITION
Stop before implementation if HTTP bearer/detail parity is rejected or guest/expiry/revoke/refresh behavior is unverified.

DELIVERABLE
The exact expanded core-and-pack entity matrix, live counts, raw MQTT field inventory, public-source corroboration, clear gaps and a safe implementation boundary.
```
