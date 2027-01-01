# Read and control scope — D0 and SolarFlow

> **Historical evidence:** This page records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only.

> English primary version: [CONTROL_SCOPE.md](CONTROL_SCOPE.md) · Deutsche Fassung: [CONTROL_SCOPE.de.md](CONTROL_SCOPE.de.md)

Status date: 2026-12-22

## Purpose

This document separates reading data from changing a device. It prevents a read-only integration from becoming a control system by assumption and records which write fields deserve further review.

The **Zendure Cloud (read-only)** integration remains read-only. It does not publish MQTT and does not call any write endpoint. No device control is implemented in this repository.

## Write-capability check — 2027-01-01 (v2.1.0)

A static review of the v2.1.0 integration code after the live HEMS-off verification confirmed that the implementation is still read-only:

- `client/api.py` defines six endpoint paths: sign-in `auth/app/token` and the read endpoints `productModule/device/queryDeviceListByConsumerId`, `hems/system/list`, `hems/system/detail`, `device/solarFlow/detail` and `device/ct/circuit/detail`. All requests use HTTPS `POST` with signed JSON bodies as the transport; the client has no write, set, command or delete method.
- `coordinator.py` calls only sign-in, device lists and the three detail/read methods. `__init__.py` forwards only `Platform.SENSOR`; the integration registers no Home Assistant services and exposes no `number`, `select`, `switch` or `button` entities.
- The HEMS limit sensors (`hems_charge_limit_w`, `hems_discharge_limit_w`, `hems_current_limit_a`) are read-only diagnostic sensors mapped from `hems/system/detail`; they are not setpoints. No endpoint path for writing these limits is known or present in the code.
- No MQTT client or publish path remains in the integration since v2.0.0.

The live 2027-01-01 readback proves only the read side under the disabled HEMS switch; it is not a live write test. No cloud write request was sent. Whether the cloud accepts writes for SolarFlow fields remains `unknown`. Future candidates and rejection decisions remain unchanged: only `socSet`, `minSoc` and, with lower priority, `inverseMaxPower` remain candidates for a separate, explicitly authorized manual control project; D0 and HEMS arbitration writes remain rejected, and every write test needs the prerequisites listed above.

## Gremium decision — 2026-12-22

The panel reviewed integration architecture, live HEMS behavior and security/API maturity.

| Perspective | Conclusion |
|---|---|
| Integration technique | Keep the read-only architecture. `socSet` and `minSoc` are live-reported fields but lack enough live write evidence. `inverseMaxPower` is a documented output-boundary field but has no live write proof. `acMode`, `inputLimit`, `outputLimit`, `smartMode`, `gridReverse`, `gridStandard`, `gridOffMode` must not become independent HA setpoints. |
| Live/HEMS maturity | HEMS on/off and heartbeat behavior are live-verified. HEMS is the primary writer and must not compete with a second controller. Cloud polling and MQTT reconnect timing are too slow and uncertain for real-time power control. |
| Security/API maturity | No write contract, write echo, official rights model or firmware matrix has been verified. Cloud-access credentials and MQTT credentials also require explicit least-privilege handling. No control implementation is approved. |

**Overall verdict:** no write implementation is currently approved. The only future control candidates are manual, separately authorized configuration limits: `socSet`, `minSoc`, and — with lower priority — `inverseMaxPower`. Every write test needs the HEMS-off or documented external-control mode, live readback, firmware identification, rollback and explicit owner approval.

## Smart Meter D0 — no write path is meaningful

The Smart Meter D0 is a measuring device. It reports grid power and meter information; it is not a battery or inverter controller.

| Area | Decision |
|---|---|
| Developer Platform / Developer MQTT | Temporarily unsupported for the D0, according to Zendure support on 2026-12-22. |
| User/account cloud login | Read-only cloud detail and MQTT routes are used in this project and are sufficient to expose D0 measurements. |
| Local HTTP `GET /properties/report` | A local read method was tested successfully; this is a read-only route. |
| Local MQTT | A possible read route; not needed for write-capability evaluation. |
| `/properties/write` | No D0 write fields or control purpose are documented or verified. Do not test or implement D0 writes. |
| D0 configuration, reset or broker changes | Outside scope. Such writes need a separate, official Zendure specification and an explicit safety review. |

### Further read options to investigate

These are read capabilities or data channels, not control requests:

1. **Official Zendure cloud detail API**, using the account login and `device/ct/circuit/detail` for supported D0 device references.
2. **Cloud MQTT report stream**, subscribing passively to the D0 `properties/report` topic where keys and device discovery are available.
3. **Local HTTP report stream**, `GET /properties/report`, including IP discovery and stale-value handling.
4. **Local MQTT report stream**, if Zendure documents it for the D0 firmware and it remains usable with HEMS enabled.
5. **Authorized cloud-key route**, to determine whether it gives read parity with the account login and no longer requires password login.
6. **Historical-data export**, under the EU Data Act route, for counters and timestamps that may not be available through live APIs.

None of these options creates a D0 write capability. The implementation sequence and evidence schema are in [DAILY_PLAN.md](DAILY_PLAN.md). A Data Act export, for example, may be useful for historical billing or calibration but does not solve live Home Assistant control.

## SolarFlow 800 — primary write candidates

The following fields are primary candidates only for a future, separate control project. They must not be added to the read-only integration.

| Field | Intended meaning | Recommendation | Evidence / reason |
|---|---|---|---|
| `socSet` | Target charge state | **Future control candidate** | Raw value is in 0.1-percent steps (1000 means 100%). Useful as a user configuration. HEMS may overwrite it. A live app echo and command acknowledgement are required. |
| `minSoc` | Minimum battery state of charge | **Future control candidate** | Useful as a reserve setting. The discharge event did not demonstrate that it is a hard stop. Live behavior is therefore open. |
| `inverseMaxPower` | Maximum inverter power | **Future control candidate** | Useful for a regional or safety power cap. Device and cloud readings are both 800 W in the existing snapshot. Grid and backup behavior must be checked before dynamic use. |

These three fields are configuration or boundary values, not reasons to bypass HEMS. A manual, explicit setting is a different use case from a controller changing them every minute.

## Gremium review of other write fields

### Context

Zendure HEMS is designed to control the battery and grid behavior automatically. In that configuration, Home Assistant must not become a competing live regulator. `sf_hems_active` is a read-only heartbeat indicator; it is not a write or handover protocol.

Evidence levels used below:

- **static**: stated in source, ZenSDK property reference or local documentation;
- **live-verified**: confirmed on the user's hardware or HAOS installation;
- **experimental**: observed once or with limited conditions;
- **unknown**: not demonstrated.

### Decisions

| Field | Gremium decision | Technical and HEMS reason | Gate before any later implementation |
|---|---|---|---|
| `acMode` | **Reject for HA live control** | Direct charge/discharge mode is a primary HEMS actuator and can conflict with automatic scheduling. | No implementation while HEMS is active. |
| `inputLimit` | **Reject for automatic polling-based control** | It is an AC charging limit, but HEMS already owns the charging rate. Cloud observations showed a different field and caution is required. | Confirm field semantics, echo and allowed range for the actual model. |
| `outputLimit` | **Reject for automatic polling-based control** | It is a discharge/output limit and overlaps HEMS dispatch. It may be used only as an explicit user cap in a separate project. | Live readback, exact range, HEMS conflict test and rollback. |
| `smartMode` | **Reject** | Changes operating behavior rather than a bounded setpoint. It can alter automation and persistence. | No dynamic use; OEM documentation and a reversible test are required. |
| `gridReverse` | **Reject** | Grid/export behavior is safety- and law-sensitive. | Regional rules and a live grid test would be required. |
| `gridStandard` | **Reject** | Regional grid configuration is not a normal dashboard control. | Only installer/OEM configuration; no HA automation. |
| `gridOffMode` | **Reject** | Controls bypass/off-grid operating behavior and can interrupt normal operation. | OEM support and explicit HEMS-off test. |
| `passMode` | **Unknown / reject** | Not established in the existing evidence set and can affect power routing. | No write until field meaning and write range are documented. |
| `buzzerSwitch`, `masterSwitch` and unknown vendor switches | **Reject** | Low value for energy control; master switching can stop the system. | Not a priority; require explicit OEM-supported semantics. |
| `batCalTime` | **Reject** | Battery calibration timing; unauthorized modification is explicitly discouraged in public property documentation. | No implementation. |
| `Fanmode`, `Fanspeed` | **Reject** | Thermal and service functions, not energy control. | No implementation. |
| HEMS write flags and vendor handover fields | **Reject** | These can switch ownership or override automatic HEMS behavior. | Keep only passive HEMS heartbeat/status reporting. |

## HEMS arbitration rule

The integration may report HEMS activity, but it must not attempt to write settings on top of it.

For any future control project, the minimum rule is:

1. **HEMS is the primary writer** unless the user explicitly switches to a documented external-control mode.
2. Writes are disabled by default.
3. An explicit control-enabled switch is separate from the read-only integration.
4. D0 stale values and SolarFlow stale values stop control immediately.
5. One writer owns the control loop; Home Assistant and the Zendure app must not send different dynamic values.
6. Every write has a bounded range, a timeout and a reversal action.
7. The target is read back after a write and remains a candidate until confirmed or rolled back.
8. Cloud polling is not a real-time control transport for rapidly changing power setpoints.

## Recommended rollout

### Phase 1 — stay read-only

- Improve D0 read coverage over the account cloud, passive MQTT and the local report route where supported.
- Improve stale, outage and HEMS-on/off evidence.
- Do not add write entities or services.

### Phase 2 — manual configuration only

Only after explicit owner approval and live verification:

- `socSet`
- `minSoc`
- `inverseMaxPower`

Manual limits may be exposed as numbers or configuration controls, but not as high-frequency automation setpoints.

### Phase 3 — no dynamic D0 control

The D0 remains a sensor. Its only control relationship is indirect: another system can use its grid reading to regulate a battery through a separately authorized control project.

### Rejected phase

Do not implement dynamic `acMode`, `inputLimit`, `outputLimit`, `gridReverse`, `gridStandard`, `gridOffMode`, smart mode, fan, calibration or master-switch writes as part of the D0/SolarFlow monitoring project.

## Evidence to record before live control

- Firmware version and exact SolarFlow 800 model.
- HEMS state before and after every write.
- Field echo or device confirmation.
- App comparison of `socSet`, `minSoc` and `inverseMaxPower`.
- Timeout and stale-value behavior.
- Behavior after Home Assistant restart and cloud/MQTT outage.
- A safe rollback from every test setting.
- Whether the Zendure app or HEMS overwrites the external setting.

No write tests have been performed for this scope document. They require the owner's explicit approval and must be reversible.
