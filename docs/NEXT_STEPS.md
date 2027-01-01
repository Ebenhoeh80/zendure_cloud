# Next Steps

> English primary · Deutsche Fassung: [NEXT_STEPS.de.md](NEXT_STEPS.de.md)

Status date: 2027-01-01

## Current state

- `v2.1.0` is the current published release. It uses HTTPS cloud polling only: no MQTT transport, no publish path and no device write path.
- The HACS default-catalog PR [`hacs/default#16805`](https://github.com/hacs/default/pull/16805) was approved and merged on 2027-01-01 (merge `52c99dba44f8c54bb87c7634969c398baf586a17`). The repository is now in the default catalog; HACS installations may need one catalog refresh before direct discovery updates.
- Live HAOS evidence on 2027-01-01: entry loaded, Manifest `2.1.0`, HACS installed `v2.1.0`, 55/55 entities available, Health `ok`, Diagnostics `issues: []`, HEMS `1200/800/63`, 0 system-log Zendure entries and 0 repairs.
- HEMS-off live verification kept the integration stable for more than 14 hours with the app-side HEMS switch disabled. The app switch is user-reported; the HA readback is live evidence for the HTTPS fallback.
- Existing regressions cover HEMS limits, HEMS-off direct polling, dynamic devices, outages, reauthentication and hypothesis-disable defaults.

## Priority 0 — protect the accepted state

1. Keep the HACS catalog merge and live install evidence in the project record.
2. Do not publish a patch release unless code or security behavior changed. HACS acceptance does not justify a release without a gate.
3. Keep the `v2.1.0` release asset, SHA-256 and HAOS rollback evidence intact.

## Priority 1 — close remaining evidence gaps

4. **Independent 24-hour HTTPS soak**
   - Verify HEMS-off and HEMS-on continuity in repeatable runs.
   - Cover reload, cloud outage, HTTP 401/reauth and direct-device fallback.
   - Use redacted data and retain evidence dates.

5. **App field comparisons**
   - Independently compare `outputPower`/`chargePower`, battery direction, PV2/PV4 non-zero channels, `todayEnergy`, temperature units and grid modes.
   - Keep `hypothesis` labels until evidence exists.

6. **Options hardening**
   - Treat malformed stored poll intervals as the default 60 seconds.
   - Add a regression test for invalid legacy option values.

7. **API contract completion**
   - Keep [API.md](API.md), [ENGINEERING.md](ENGINEERING.md), endpoint field classifications and all translations aligned.
   - Mark every historical MQTT statement as historical only.

## Priority 2 — strengthen Gold/Platinum quality

8. Keep integration/client coverage at or above 95%.
9. Review user-facing German, French and Spanish strings by native review when available.
10. Add a redacted public API contract test to detect endpoint removal or undocumented write methods.

## Public-write and release rule

Public PR/issue comments, merges, tags and releases follow the project risk rules. A release needs the four-perspective Gremium, live gate and rollback evidence. Documentation-only PRs may proceed under the existing public-write approval if all checks and live pre/post readbacks are complete.

## Rollback rule

Do not publish or merge a public code release until code, tests, Hassfest, HACS validation, manifest/tag consistency, release ZIP and rollback evidence are green.
