# Lessons learned

> English primary · Deutsche Fassung: [LESSONS_LEARNED.de.md](LESSONS_LEARNED.de.md) · Français: [LESSONS_LEARNED.fr.md](LESSONS_LEARNED.fr.md) · Español: [LESSONS_LEARNED.es.md](LESSONS_LEARNED.es.md)

Status date: 2027-01-01.

## Project lessons

| Lesson | Problem | Preventive rule |
|---|---|---|
| Removed transport stays documented | API and engineering pages described an MQTT implementation after the code and release had removed it. | Keep historical sections dated and have an explicit current-implementation block; grep API/engineering docs against runtime files before release. |
| Live evidence is not app evidence | HA availability or live fields do not prove a manufacturer-app reading or write acceptance. | Separate `live`, `measured`, `derived`, `hypothesis`, `verified` and `unknown` explicitly. |
| HEMS-off discovery needs a fallback | The app can omit a known SolarFlow when **Add to HEMS** is disabled. | Seed known supported devices from the HA device registry and keep direct-detail fallback read-only. |
| One device failure must not collapse all devices | Cloud detail failures can affect only one model or endpoint. | Isolate detail exceptions per device and hold stale values for at most 120 s. |
| HACS readiness needs live post-readback | A green PR and release do not prove the catalog, live entry or HACS update state. | Check merge state, catalog entry, manifest, installed version and entity health after publication. |
| Public text can become stale | README and NEXT_STEPS retained pre-merge or pre-release HACS statements. | Add a dated status addendum and update current docs immediately after external events. |
| Secrets must not enter reports | Diagnostics, logs and reports can expose account/device identifiers. | Redact entry data and identifiers; report repository and evidence paths instead of secrets. |
| Entity IDs are product compatibility | Renaming keys changes unique IDs and can orphan history. | Never rename entity keys; change display names or translation strings only. |
| Stored energy totals need invalid-data handling | Corrupt `.storage` data must not create false counters or crash setup. | Reset and warn on malformed state, then count from the first valid post-reset sample. |

## Archived predecessor and developer route

- A local predecessor, `Zendure-HAOS`, existed before `zendure_cloud`. It used the account/password route and a public developer-route prototype to request MQTT access; it also contained Windows/PowerShell capture helpers. It was not a Home Assistant integration and is no longer maintained.
- The developer route was not usable as the project basis: the test periods delivered no useful SolarFlow/D0 MQTT data, and developer credentials were stored outside the repository. Raw captures, serials and credentials were never added to `zendure_cloud` or this documentation.
- `zendure_cloud_ro` was superseded by `zendure_cloud`. The current integration uses signed HTTPS polling, redacted diagnostics and read-only HEMS/D0/SolarFlow discovery. There is no MQTT live feed, developer credential, keyring, publish or device-write path in the current repository.
- The predecessor's lessons remain: keep protocol evidence separate from live HA evidence, isolate transport changes, preserve old behavior as dated history and never retain credentials or raw captures in public repositories.


- HACS default catalog PR `#16805` was merged on 2027-01-01.
- `v2.1.0` uses HTTPS cloud polling only.
- Live HEMS-off verification kept 55/55 entities available for more than 14 hours on 2027-01-01.
- HEMS limits were `1200 W`, `800 W` and `63 A` in the live readback.
- No cloud write request or MQTT connection was used for the HEMS-off verification.

## Open questions

- Independent app comparison for `outputPower`, `chargePower`, PV channels and battery direction.
- Cloud write acceptance remains unknown; no write endpoint is implemented.
- Shared-device paging beyond the first 50 home-system entries is not measured.
- The HTTPS-only 24-hour soak remains open and should be repeated after code changes.
