# Gold-standard implementation plan

> **Historical evidence:** This page records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only.

> English primary version: [GOLD_STANDARD_PLAN.md](GOLD_STANDARD_PLAN.md) · Deutsche Fassung: [GOLD_STANDARD_PLAN.de.md](GOLD_STANDARD_PLAN.de.md)

Status date: 2026-12-22

Release candidate: `1.0.3`

## Objective

Reach and preserve Home Assistant Gold-level operation without a function loss, public write, live device write or release publication.

The implementation must remain read-only: no MQTT publish, no D0 write, no SolarFlow write and no HEMS ownership change.

## Gremium decision

The integration, live/HEMS, security/API and overall-picture reviews converge on this order:

1. complete local and HAOS regression evidence;
2. keep the source and release artifacts unambiguous;
3. harden MQTT/TLS and diagnostics without changing existing compatibility;
4. only then perform a fresh live HAOS or HEMS/D0 readback;
5. keep control work in a separate, owner-approved project.

## Executed in this pass

- WSL/Python 3.14 test environment and wrappers.
- Full HAOS suite: 298 tests after the latest local work; full client suite 189 tests; integration/client coverage 97%.
- Live MQTT callback invalidation and live-value timeout regression coverage.
- Runtime Data assigned before the setup first refresh.
- Setup-Retry Diagnostics fallback and credential redaction tests.
- Release consistency script and tests for manifest, tag, changelogs and READMEs.
- Migration no-op/future-version tests and release preflight coverage.
- Dynamic shrink/re-add and stale-detail lifecycle coverage.
- MQTT TLS with verification-only mode: `tls_verify=false` is rejected.
- Manifest uses Hassfest-compatible `paho-mqtt>=2.1.0`; the isolated WSL test environment pins `paho-mqtt==2.1.0`.
- Broader Diagnostics redaction for session, broker and device identifiers.
- No public tag, release, PR, issue or HACS action.

## Next local work

| Priority | Work | Done when | Risk |
|---|---|---|---|
| P0 | Run a clean migration matrix for versions 1 and 2, options, custom/legacy keys and entity IDs. | Repeated reload/restart tests are green. | Low |
| P0 | Extend dynamic-device shrink/re-add and pack growth/shrink tests. | Full/list→empty→re-add flow is green. | Low |
| P0 | Verify no publish/write path exists in source and tests. | Static and test evidence is green. | Low |
| P1 | Keep Plain TCP as an explicit compatibility mode and warn before setup/use. | The option text and docs state TLS/compatibility consequences. | Medium |
| P1 | Complete a final source audit for remaining insecure TLS or publish/write paths. | Negative tests prove no insecure TLS or write start. | Low/Medium |
| P1 | Pin reusable and GitHub actions to approved immutable references. | Workflow comments and pins are reviewed locally. | Medium |
| P1 | Add a release consistency job and exact-clean-commit preflight. | Release workflow cannot start if manifest/tag/changelogs/tests fail. | Low |
| P2 | Evaluate async Paho transport replacement. | Separate branch, no behavior change before evidence. | Medium/High |
| P2 | Complete native-speaker French, German and Spanish documentation review. | User-facing terms are consistent. | Low |

## Live gates requiring approval

A dated live readback of the existing installation is recorded in [1.0.3_LIVE_GATE.md](docs/1.0.3_LIVE_GATE.md). It is not candidate deployment evidence.

- Fresh HAOS readback of the exact candidate commit: entry loaded, entities available, MQTT heartbeat and reload behavior.
- HEMS on/off and stale/reconnect/reauth test with a real config entry.
- D0 discovery and read-only field matrix through owner account, shared account or guest account.
- Repeated Cloud/MQTT outage and 24-hour recovery soak.
- Independent app comparisons for PV, battery, temperature and grid modes.

No live write is required for these gates.

## Control gate

The only future control candidates are `socSet`, `minSoc` and, lower priority, `inverseMaxPower`. They remain outside this integration.

Rejected independent HA controls include:

- `acMode`
- `inputLimit`
- `outputLimit`
- `smartMode`
- `gridReverse`
- `gridStandard`
- `gridOffMode`
- fan, calibration, master-switch and vendor handover fields

Before any future control canary: explicit owner approval, HEMS/external-control mode, firmware/model matrix, readback, bounded range, timeout and rollback are mandatory.

## Completion and rollback

The implementation is Gold-ready locally when:

- WSL and HAOS suites are green on the exact commit;
- integration and client coverage stay at or above 95%;
- setup, reauth, stale, HEMS, dynamic device and TLS regressions pass;
- release consistency, tag and changelog checks pass;
- no secrets or identifiers appear in logs or diagnostics;
- live evidence is dated and redacted;
- the previous release remains available for rollback.

No merge, tag, release, PR, issue, HACS or live write is included in this plan.
