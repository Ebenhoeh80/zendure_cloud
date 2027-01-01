# Engineering notes: architecture, data flow, failure modes and quality gates

> English primary version · Deutsche Fassung: [ENGINEERING.de.md](ENGINEERING.de.md) · Français: [ENGINEERING.fr.md](ENGINEERING.fr.md) · Español: [ENGINEERING.es.md](ENGINEERING.es.md)

> **Current implementation:** commit `2e5913d`, release line `v2.1.0`, HTTPS cloud polling only. Historical MQTT and live-feed evidence is retained in dated changelog/release sections, not as current architecture.

## 1. Architecture

| Component | File | Current responsibility |
|---|---|---|
| HTTP client | `client/api.py` | Signed HTTPS `POST` login, own/shared device discovery, HEMS detail, SolarFlow detail and D0 detail. Read endpoints only. |
| Public app key/signature | `client/crypto.py`, `const.py` | Parses the bundled public app-key protocol data and creates the signed request headers. |
| Mapping | `client/mapping.py` | Converts cloud payload fields to measurements with `verified`, `derived`, or `hypothesis` evidence status. |
| Coordinator | `coordinator.py` | Poll session, device recovery, stale-value holding, HEMS devices, energy integration and reauthentication repair. |
| Entities | `sensor.py`, `entity.py` | Stable unique IDs and sensor descriptions. No MQTT/live service entities. |
| Config flow | `config_flow.py` | Setup, reauthentication, reconfiguration and poll options. |
| Diagnostics | `diagnostics.py` | Redacted config entry and measurement dump. |
| Entry lifecycle | `__init__.py` | Creates the coordinator, performs first refresh and unload setup. |

The `client/` package is independent of Home Assistant and uses the Home Assistant shared `aiohttp` session only through `ZendureApi` construction.

## 2. Data flow

```text
Home Assistant
  -> config flow/coordinator
  -> ZendureApi.login/auth/app/token
  -> own device list
  -> optional shared home-system/device discovery
  -> HEMS system details
  -> SolarFlow/D0 detail reads
  -> mapping/evidence classification
  -> coordinator data
  -> sensor entities
```

One poll:

1. Sign in if no active session exists.
2. Read the own-device list.
3. Read shared home systems and merge them by device ID, with own devices first.
4. Seed known supported devices from the Home Assistant device registry if discovery temporarily omits them.
5. Read D0 and SolarFlow details, isolating malformed or failed devices.
6. Read HEMS system details and publish HEMS limits only when complete values exist.
7. Integrate positive power samples into estimated battery/PV energy totals.
8. Apply the 120-second hold only to known detail values of devices that fail; full device-list failure makes entities unavailable immediately.

## 3. Transport and session rules

- HTTPS with 30-second request timeout.
- Default base `https://app.zendure.tech/v2/`; a sign-in-returned region URL is used only when it starts with `https://`.
- Session token stays in memory.
- Password is stored in the Home Assistant config entry.
- A 401 during a poll triggers one new sign-in and one poll retry.
- A second rejection starts reauthentication and stops polling until credentials are corrected.
- No MQTT broker connection, no broker credentials, no live overlay and no publish path are implemented.

## 4. HEMS and HEMS-off discovery

`hems/system/list` reads the first 50 visible home systems. `hems/system/detail` supplies `chargeLimit`, `dischargeLimit` and `currentLimit` for the HEMS entities.

If **Add to HEMS** disables discovery and an already known SolarFlow is omitted from account/system lists, the coordinator recovers the model and device ID from the Home Assistant device registry and calls `device/solarFlow/detail` directly. D0 registry recovery follows the same principle.

A live HEMS-off re-verification on 2027-01-01 kept 55/55 entities available for more than 14 hours while the app-side switch state was user-reported. HEMS limits were 1200 W, 800 W and 63 A. This is live HA evidence, not a direct app/API capture.

## 5. Failure modes

| Failure | Current behaviour | Recovery |
|---|---|---|
| Cloud or login network timeout | Poll fails and entities become unavailable at setup/poll scope. | Next regular poll. |
| HTTP 401/code 401 | One sign-in and one retry. | Reauthentication repair after a repeated rejection. |
| Shared home-system/device failure | Own devices continue; shared cache expires after 3600 s. Shared path is paused 600 s after failure. | Next successful shared path request. |
| One device detail fails | Last values held at most 120 s. Other devices continue updating. | Next successful detail read. |
| Malformed device detail | Device warning once, held values or unavailable. | Next successful mapped answer. |
| Empty device list | Accepted; supported known registry devices are considered for direct poll. | Next successful list/detail update. |
| HEMS detail fails | Existing HEMS values held at most 120 s. SolarFlow/D0 remain independent. | Next successful HEMS detail. |
| Stored energy data corrupt/unreadable | Reset to empty totals for unreadable/corrupt data; warning, no false counter carryover. | Next save writes a valid state. |

## 6. Evidence status

- `verified`: compared with a Zendure app reading or independently live-measured.
- `derived`: calculated or follows consistently from payload structure, but not directly app-verified.
- `hypothesis`: plausible but unconfirmed. Hypothesis entities are disabled by default.

Evidence labels are attached to entities and diagnostics. Unit, mock, live and hardware evidence remain separate.

## 7. Quality gates

The repository CI runs Ruff, Ruff format, pytest, release-consistency, integration/client coverage, MyPy, Hassfest, HACS validation and CodeQL. The local WSL script runs the same core test, coverage and typing gates.

Minimum requirements for a code change:

- 224 tests and 5 subtests or the expanded current suite must pass.
- Integration and client coverage stay at or above 95%.
- Ruff, Ruff format and MyPy pass.
- Release metadata and four-language documentation stay consistent.
- No credential, private key, account identifier, device serial or token is added to code, docs or logs.
- Existing entity keys and unique IDs are not renamed without migration and regression tests.

## 8. Rejected or deferred options

- MQTT live transport was removed; it is not reintroduced without verified broker trust and a maintainer security review.
- Device writes, D0 control, SolarFlow write and HEMS arbitration are outside the current integration.
- A full list of all device fields is not claimed; new SolarFlow numeric/boolean fields must be mapped or explicitly classified.
- HTTP polling remains the complete source; live overlays are not used.
- Shared-device paging beyond the first 50 home-system entries remains an open limit unless live evidence requires it.

## 9. Lessons learned

- Never describe a removed transport as implemented current architecture.
- Keep historical evidence dated; do not silently rewrite old changelog or incident records.
- A live HA result does not prove an app payload comparison or cloud write acceptance.
- `HEMS-off` recovery needs in-memory and device-registry fallback because discovery can omit existing supported devices.
- Failed detail reads should be isolated per device and stale-value windows limited.
- HACS and live installation evidence must be read back separately from source/CI evidence.

See [LESSONS_LEARNED.md](LESSONS_LEARNED.md), [API.md](API.md) and [entity-catalog.md](entity-catalog.md).
