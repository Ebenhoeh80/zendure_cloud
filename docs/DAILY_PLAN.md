# 14-day plan — D0 reading and SolarFlow control evidence

> **Historical evidence:** This page records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only.

> English primary version: [DAILY_PLAN.md](DAILY_PLAN.md) · Deutsche Fassung: [DAILY_PLAN.de.md](DAILY_PLAN.de.md)

Status date: 2026-12-22

## Objective

Build a complete, evidentiary read-only D0 and SolarFlow path, then decide only through live evidence whether a separate, manually controlled SolarFlow configuration project is safe.

This plan does not authorize device writes. No D0 write is considered. SolarFlow writes start only after explicit owner approval and the gates in this document.

## Scope guardrails

- The `zendure_cloud` integration remains read-only.
- The D0 is a measuring device. It never receives control commands.
- HEMS remains the primary writer unless the owner approves a documented external-control mode.
- `socSet`, `minSoc`, and later `inverseMaxPower` are the only future control candidates.
- `acMode`, `inputLimit`, `outputLimit`, `smartMode`, `gridReverse`, `gridStandard`, `gridOffMode`, fan/calibration/master-switch fields and vendor handover fields remain rejected for independent HA control.
- Live control data older than 120 seconds blocks all future control decisions.
- No placeholder, stale meter value or missing P1/D0 reading may become a control setpoint.
- Credentials, serial numbers and private keys remain masked or local only.

## Quickwins completed in this review

- Added English/German read and control scope documents.
- Linked scope decisions in API notes, roadmap and public README files.
- Recorded the D0 as a read-only measuring source.
- Recorded the HEMS-aware SolarFlow candidate and rejection matrix.
- Added an evidence vocabulary and explicit no-write baseline.
- Added MQTT feed-generation invalidation and live-value timeout callbacks.
- Assigned `runtime_data` before the first setup refresh and made diagnostics usable during setup retries.
- Added WSL/Python 3.14 setup, 298-test HAOS validation and 95-percent integration/client coverage gates.
- Added release preflight gates for manifest/tag and localized changelog consistency.

## Daily execution plan

| Day | Work | Deliverable | Evidence required | Stop or approval condition |
|---|---|---|---|---|
| 1 | Confirm repository, branch, diff, tests and documentation scope. | Clean diff and quickwin readback. | Git status, diff check, test status. | Stop if unrelated existing changes are present. |
| 2 | Verify D0 discovery with a shared/guest account and the account cloud. | Account, HEMS and device-list matrix. | D0/HEMS present or absent, HTTP code, redacted payload fields. | No write calls. |
| 3 | Verify `device/ct/circuit/detail`. | D0 field map and unit/scaling table. | Timestamp, total power, phases, counters, response structure. | Stop if identity or units are inconsistent. |
| 4 | Verify passive D0 Cloud MQTT. | Topic list and live-message map. | Topic suffix, message age, field values, app comparison. | Stop on broker authorization or stale topic mismatch. |
| 5 | Verify local D0 HTTP reads. | IP discovery and `/properties/report` snapshot. | One reboot, five-minute sample, fields and 1-W/field error. | Stop if HTTP mode is unstable or firmware-specific. |
| 6 | Evaluate local D0 MQTT and historical export. | Read-only channel recommendation. | Broker behavior, reconnect, historical JSON/CSV, timestamps. | No broker writes or configuration changes. |
| 7 | Record HEMS baseline for the SolarFlow. | Firmware/model/HEMS matrix. | HEMS on/off, heartbeat, app state, firmware, live values. | Stop if heartbeats cannot be distinguished from stale MQTT. |
| 8 | Build a write-shadow model only. | Simulated setpoint table and expected readback. | No network publish; only formulas and state transitions. | No device write. |
| 9 | Owner review and control approval gate. | Signed local gate record. | Four-perspective review, rollback, stop conditions. | Stop until explicit owner approval exists. |
| 10 | Optional reversible `socSet` canary. | One bounded value change and readback. | Pre/post app, cloud, HEMS, echo, timeout, restoration. | Stop on missing readback, HEMS conflict or firmware mismatch. |
| 11 | Optional reversible `minSoc` canary. | One bounded value change and readback. | Hard/soft limit evidence, app value, discharge behavior. | Stop if discharge behavior or HEMS overwrites the value. |
| 12 | Optional reversible `inverseMaxPower` canary. | One bounded power limit and readback. | Grid, backup, export, app, output power, rollback. | Stop on unsafe export, region conflict or no readback. |
| 13 | 24-hour failover and rollback soak. | Resilience report. | Cloud/MQTT outage, restart, stale values, HEMS re-enable, restoration. | Reject if stale data can trigger control or a failed write persists. |
| 14 | Four-perspective release review. | Go/no-go record and roadmap update. | Integration, live/HAOS, security/API, end-user impact. | No public or live release without approval. |

## Evidence record for every run

| Field | Required entry |
|---|---|
| Run ID | Unique local value, no account or device identifiers in public output. |
| Date and timezone | ISO 8601 UTC plus local timezone. |
| Hardware | Exact model and firmware. |
| HEMS state | Before, during and after. |
| Route | Cloud HTTP, cloud MQTT, local HTTP or local MQTT. |
| Field name | Raw and normalized field name. |
| Unit and scale | Raw unit, scale and normalized unit. |
| App value | Direct app reading, with approximate timestamp. |
| Integration value | HAOS entity value and timestamp. |
| Live value age | Seconds or unavailable. |
| Write requested | `no` until the owner-approved stage. |
| Write result | Not applicable, success, timeout or rollback. |
| Readback | App, cloud or local value after the operation. |
| HEMS conflict | None, confirmed conflict or unknown. |
| Reversal | Exact previous value and successful restoration. |
| Evidence level | `measured`, `live-verified`, `derived`, `hypothesis`, or `unknown`. |
| Follow-up | Blocking issue, next test or accepted limitation. |

## Control gate

Every future write attempt requires all of the following:

1. Exact firmware/model matrix entry.
2. Explicit external-control or HEMS-off mode.
3. One active writer and no competing app/HEMS command.
4. Bounded setpoint range and hard timeout.
5. Independent D0/P1 grid source if power control depends on it.
6. Readback and app verification.
7. Automatic neutral/rollback action on stale or lost communication.
8. One-person or two-person owner approval for the canary window.
9. A 24-hour or longer failure/rollback soak for repeated use.

If any item is unknown, the result is `unknown`, not `verified`, and control is not enabled.

## Rejected-control baseline

Do not implement dynamic independent controls for:

- `acMode`
- `inputLimit`
- `outputLimit`
- `smartMode`
- `gridReverse`
- `gridStandard`
- `gridOffMode`
- pass, fan, calibration or master-switch fields
- Vendor handover or HEMS ownership fields

These fields require a single, OEM-documented control architecture if they are ever revisited.

## Completion definition

The read-only D0/SolarFlow work is complete when the field, unit, freshness and HEMS behavior are documented and repeatable. Future control work is complete only after live readback, rollback, failover and four-perspective approval.

## Related documents

- [Read/control scope](CONTROL_SCOPE.md)
- [Next steps](NEXT_STEPS.md)
- [API notes](API.md)
- [HEMS-off live verification](HEMS_OFF_LIVE_VERIFICATION.md)
- [Findings](FINDINGS.md)
