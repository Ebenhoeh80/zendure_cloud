# Development notes

> English primary version: [development-notes.md](development-notes.md) · Deutsche Fassung: [development-notes.de.md](development-notes.de.md) · Version française: [development-notes.fr.md](development-notes.fr.md) · Versión en español: [development-notes.es.md](development-notes.es.md)

These notes are for contributors and maintainers. For users, see the [README](../README.md).

## 1. Architecture

The repository has two layers.

**Client library** (`custom_components/zendure_cloud/client/`):

- `crypto.py`: parses the bundled app public key (Base64 SPKI), builds the request signature and the RSA encryption used for the login.
- `api.py`: HTTP client (`ZendureApi`), session handling, device discovery, error types `ApiError` and `AuthError`.
- `mapping.py`: turns raw cloud payloads into `Measurement` objects with a key, value, unit, evidence status and a short evidence note.
- `mqtt_feed.py`: parser for live `/report` and energy messages, and the topic routing. Covered by tests.
- `mqtt_live.py`: live feed over the cloud MQTT broker (paho-mqtt), plain TCP on port 1883 by default; optional TLS on port 8883 with pinned RootCA/leaf/issuer/signature preflight and Paho chain verification. It only subscribes and never publishes.

The client package does not import Home Assistant. This is what allows the library tests to run without Home Assistant (see section 2).

**Home Assistant integration** (`custom_components/zendure_cloud/`):

- `coordinator.py`: a `DataUpdateCoordinator` that polls at the configured interval (default 60 seconds, `DEFAULT_POLL_INTERVAL_S` in `const.py`; range 10 to 300 seconds, `MIN_POLL_INTERVAL_S` and `MAX_POLL_INTERVAL_S`). The blocking client calls run in the executor.
  - One login per session. Unsupported device types are skipped.
  - After a sign-in, the coordinator starts the MQTT feed if the sign-in answer contains broker data. Live values older than 120 seconds (`MQTT_MAX_AGE_S`) are no longer used. A failing feed does not stop the polling. A failing detail request of one device keeps its last values for at most 120 seconds (`DETAIL_MAX_AGE_S`); then the device leaves the result and its entities show "unavailable".
  - If the cloud rejects the session (`AuthError`), the coordinator logs in once more and retries the fetch.
  - If the second attempt is also rejected, it raises `ConfigEntryAuthFailed`. Home Assistant then starts the reauthentication flow.
  - Other API errors and network errors raise `UpdateFailed`, so the entities become unavailable until the next successful poll.
  - A rejected sign-in stops the MQTT feed (`_auth_failed`), because the feed still uses the rejected token. The reauthentication reloads the entry.
  - Errors are isolated per device. An API error or unexpected data in the answer for one device does not stop the other devices. Unexpected data is logged once per device.
  - Shared (guest or family) devices: a failure is logged once, at information level. The shared part is not requested again for 10 minutes (`SHARED_RETRY_S` in `client/api.py`). The shared devices of the last success are kept for at most 3600 seconds (`SHARED_CACHE_MAX_S`).
- `config_flow.py`: asks for account and password, then checks the sign-in and device list using the bundled app key. It also contains the reauthentication step for a changed password. Version 1 entries drop a duplicate key copy when it matches the bundled key; different legacy overrides are preserved for compatibility.
- `sensor.py`: one sensor per measurement key. Each sensor carries the `evidence_status` attribute. The platform remembers the unique IDs it has created. An entity removed from the entity registry is created again at the next update, as long as the device delivers its value. `PARALLEL_UPDATES = 0`, because the entities only read coordinator data.
- `translations/`, `strings.json`: UI texts in English, German, French and Spanish.

### Evidence status

| Status | Meaning |
|---|---|
| `verified` | Compared with the value shown in the Zendure app. |
| `derived` | Follows from the payload structure or from a consistent measurement. Not compared with the app. |
| `hypothesis` | Plausible from field names or labels. Not validated. |

Hypotheses are created but **disabled by default** (`entity_registry_enabled_default` in `sensor.py`). Reasons:

- Their meaning (sign convention, assignment of PV2 and PV4, which label means which flow) is not validated.
- Several of them were zero during the tests, so the tests do not show whether they work.
- Automations built on a wrong value would act on incorrect data without any visible error.

## 2. Test setup

Two test suites, both configured in `pytest.ini` (`testpaths = tests_ha tests`).

### Library tests (`tests/`)

```
pip install -r requirements-test.txt
python -m pytest tests
```

`tests/_client.py` loads the client package directly from its directory under the name `zendure_client`. No Home Assistant installation is needed for these tests.

### Integration tests (`tests_ha/`)

The integration tests use the Home Assistant test harness (`pytest-homeassistant-custom-component`). This harness needs Linux because it uses `fcntl`. On Windows, use WSL or a Linux machine.

- The requirement is pinned to `pytest-homeassistant-custom-component>=0.13.375,<0.14`.
- Version 0.13.375 was used for the tests. The claim that it supports Home Assistant up to 2026.10.4 is not verified in this repository. Newer Home Assistant versions may not work with it yet. If a newer Home Assistant is installed, check the harness version first.

### Continuous integration

- `.github/workflows/tests.yml` runs `python -m pytest` on `ubuntu-latest` with Python 3.14 only. This command runs both suites.
- `.github/workflows/hacs.yml` runs the HACS validation on push, on pull requests and once a week. It is skipped for private repositories.

## 3. Known limits

- **Daily counters:** UTC-midnight reset behavior was live-verified for grid import and export on 13 and 14 December 2026. Both entities use `TOTAL` with `last_reset` at `00:00:00 UTC`; existing negative long-term statistics are not retroactively rewritten.
- **Evidence limits:** PV1 and PV3 are `verified` against one app reading each; PV2 and PV4 are `derived` at 0 W only, with non-zero comparisons still open. PV total power (`solarInputPower`) and output to home (`outputHomePower`) are each `verified` against one approximately simultaneous app comparison; output to home is not total consumption or battery power alone. These observations do not establish equality between PV total and channels or grid import/export direction.
- **Other measurements:** Battery charge power is `verified` against one app value (11 W while charging); discharge power is `derived`, not app-verified. SolarFlow AC total input (`gridInputPower`) is `derived` from one charging phase compared with a measuring plug, not an app comparison; other operating modes remain open. The battery power sum and energy of the day remain `hypothesis`; other unverified fields and daily energy comparisons remain open. The calculated PV energy integrates PV1–PV4 and has not been compared with the app's daily solar total. See [FINDINGS.md](FINDINGS.md), sections 7 and 17.
- **Output limit:** the value of the output limit changed between tests. The cause is not known.
- **Single session:** in our tests, signing in with the integration logged the Zendure app out on the phone.
- **Undocumented endpoints:** Zendure does not document the endpoints or the signature scheme. A server-side change can break the integration without notice.

## 4. Lessons learned

- A custom integration domain must be unique across all installed custom integrations. A clash causes hard-to-trace setup problems.
- Deployment helper scripts must be checked for the correct domain before use.
- HACS validation runs only for public repositories. A private repository passes the workflow without being validated.
- Keep one flow per config-flow test. Verify the state of the Home Assistant test instance before retrying a failed test, so that a retry does not run on leftover state.

## 5. Method note

The request signature and endpoint behaviour were derived from the publicly distributed Zendure Android app and checked against cloud responses. The public RSA key used by app protocol version 7.2.0 is bundled in this repository; it is public protocol data, not an account credential. No app code, private keys, account credentials or captured traffic are included. A future server-side key rotation or protocol change requires an integration update.

License: Apache License 2.0 (see [LICENSE](../LICENSE)).
