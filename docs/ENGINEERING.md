# Engineering notes: architecture, data flow, failure modes, quality gates

> **Historical evidence:** This page records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only.

> English primary version: [ENGINEERING.md](ENGINEERING.md) · Deutsche Fassung: [ENGINEERING.de.md](ENGINEERING.de.md) · Version française: [ENGINEERING.fr.md](ENGINEERING.fr.md) · Versión en español: [ENGINEERING.es.md](ENGINEERING.es.md)

Cloud interface: [API.md](API.md).

This page describes how the integration works: its components and data flow, its timing constants, its threads, what can fail and how it recovers, how data is classified, which checks run, and which options were rejected. Behaviour is taken from the source code of release 0.5.1 (last updated 2026-12-10). Measurements carry a date. Anything without a source in the code or in a dated measurement is marked *unverified*.

## 1. Architecture and data flow

### Components

| Component | File | Role |
|---|---|---|
| HTTP client | `client/api.py` | Signed, read-only requests to the cloud (sign-in, device lists, details). Uses the aiohttp session that Home Assistant shares. |
| Key and signature | `client/crypto.py`, `const.py` | Parses the bundled Zendure Android app public RSA key and builds each request's signature header. The key is public protocol data, not a credential. |
| Live feed | `client/mqtt_live.py`, `client/mqtt_feed.py` | Subscribes to the cloud MQTT broker with paho-mqtt in its own thread. Parses messages. Never publishes. |
| Mapping | `client/mapping.py` | Turns raw payloads into `Measurement` objects with key, unit and evidence status. |
| Coordinator | `coordinator.py` | Polls at the configured interval (default 60 s), owns the session, starts and stops the live feed, holds values, raises the repair and the reauthentication flow. |
| Entities | `sensor.py`, `entity.py` | One sensor per device and measurement key. Availability and unique IDs. |
| Config flow | `config_flow.py` | Setup, reauthentication and reconfiguration. Checks key, sign-in and device list before saving. |
| Repairs | `repairs.py` | Fixable issue `reauth_required` after the stored password was rejected. |
| Diagnostics | `diagnostics.py` | Download with measurement values and status. Credentials and identifiers are redacted. |
| Entry setup | `__init__.py` | Creates the coordinator, runs the first refresh and sets up the sensor platform. |

The package `client/` does not import Home Assistant, so its tests run without it (section 6).

### Data flow

```
 Home Assistant (event loop)                                  Zendure cloud (outside)
 ---------------------------                                  -----------------------
 config flow ---------> ZendureApi ---- HTTPS POST ---------> sign-in, device lists, details
                           ^
 coordinator (every 60 s)--+   one sign-in per session
     |  device list -> shared path (unless paused) -> detail per supported device
     |  mapping -> held values (max. 120 s) -> fresh live values overlay (max. 120 s)
     v
 coordinator.data --------> sensor entities (one per device and key)
     ^
     | call_soon_threadsafe
 paho network thread <----- ZendureMqttFeed <--- TCP port 1883 (subscribe only) ---> broker
 coordinator, sign-in rejected ----> repair issue + reauthentication flow
 diagnostics download <----- coordinator.data + entry data (redacted)
```

One poll, step by step:

1. If there is no session, sign in. The sign-in answer also contains the broker data.
2. Read the consumer device list. If this fails, the poll fails.
3. Unless the shared path is paused, read the home systems and their device lists. Merge by device ID, own devices first.
4. Start or restart the live feed if its signature has changed (section 3).
5. Request the details of each supported device (smart meter or SolarFlow), map the answer, and on an error keep the last values for a short time (section 4).
6. Overlay live MQTT values that are at most 120 s old, store the result and update the entities.

Requests per poll (from the code, not measured): normally 2 + S + D, where S is the number of home systems on the first page and D the number of supported devices. During the 600 s pause after a failed shared path: 1 + D.

## 2. Timing constants

All values are read from the code.

| Constant | Value | Where | Purpose |
|---|---|---|---|
| `DEFAULT_POLL_INTERVAL_S`, `MIN_POLL_INTERVAL_S`, `MAX_POLL_INTERVAL_S` | 60 s default, 10 s to 300 s | `const.py` | Default and range of the cloud poll interval, set under Configure. |
| `REQUEST_TIMEOUT_S` | 30 s | `client/api.py` | Total timeout of each HTTP request. |
| `VALIDATE_TIMEOUT_S` | 65 s | `const.py` | Total time for sign-in and device list in the config flow. |
| `SHARED_RETRY_S` | 600 s | `client/api.py` | Pause before the shared path is requested again after a failure. |
| `SHARED_CACHE_MAX_S` | 3600 s | `client/api.py` | Longest age of the last successful shared device list that is still used during failures. |
| `DETAIL_MAX_AGE_S` | 120 s | `coordinator.py` | Longest time the last values of a device are kept after a failed detail request. |
| `MQTT_MAX_AGE_S` | 120 s | `coordinator.py` | Longest age of a live MQTT value that is still shown. |
| `KEEPALIVE_S` | 30 s | `client/mqtt_live.py` | MQTT keepalive interval. |
| `RECONNECT_MIN_S` | 1 s | `client/mqtt_live.py` | Shortest delay before an MQTT reconnect attempt. |
| `RECONNECT_MAX_S` | 300 s | `client/mqtt_live.py` | Longest delay between MQTT reconnect attempts. |

Other fixed values: `MQTT_PORT` is 1883 (`client/mqtt_live.py`). `NO_ESTIMATE_MINUTES` is 59940 (999 h) in `client/mapping.py`; a remaining-time value at or above it is shown as unavailable.

## 3. Concurrency and lifecycle

- **One event loop.** Config flow, coordinator, entities and diagnostics run on the Home Assistant event loop. The HTTP client is asynchronous (aiohttp). Coordinator state (values, detail timestamps, feed handle) is written only on the event loop. The only executor job is `feed.stop`, because disconnecting the paho client blocks.
- **MQTT thread.** `client.loop_start()` runs the paho network loop in its own thread. The connect and message callbacks run there. Subscriptions are made in the connect callback, so they are renewed after every reconnect.
- **Hand-over to the loop.** A parsed message is passed with `hass.loop.call_soon_threadsafe` to `_async_apply_live`, a callback on the loop. It stores the value with a timestamp, rebuilds the coordinator data and notifies the entities. It does **not** call `async_set_updated_data`, because that would restart the 60 s poll timer on every message. The message handler catches its own exceptions on the MQTT thread, because an uncaught exception would end the paho network thread and with it the live feed.
- **Feed signature.** The feed is restarted only when its signature changes: (login generation, sorted IDs of the supported devices). The login generation increases with every sign-in, so a new sign-in gets a feed with the new broker login. An unchanged feed is kept across polls.
- **Stop points.** The feed is stopped (a) when the config entry is unloaded (registered with `async_on_unload`), (b) when the signature changes, and (c) when a sign-in is rejected. In case (c) `_auth_failed` schedules the stop as a task, because the feed still uses the rejected token. The reauthentication then reloads the entry.
- **Start failure.** If the feed cannot start, a warning is logged and cloud polling continues. The signature is not stored, so the next poll tries again.
- **Ordering.** Stopping clears the live values first, then disconnects. A message that the MQTT thread handed over before the stop can still be applied afterwards (section 8).

## 4. Failure modes and recovery

| Failure | Effect | Recovery |
|---|---|---|
| Network error or timeout on a request of the poll | The poll fails (`UpdateFailed`). All entities of the entry become unavailable. | The next poll, after the poll interval. There is no retry within the same poll. |
| HTTP error or unexpected response code | As above. The log contains the code only. | The next poll. |
| Session rejected during a poll (HTTP 401 or code 401) | One new sign-in and one retry of the poll. | Automatic. If the retry is rejected too, the reauthentication row applies. |
| Stored password rejected (at sign-in or after the retry) | `ConfigEntryAuthFailed`. Repair issue `reauth_required`. Live feed stopped. Polling ends. | The user confirms the repair and enters the password. The reauthentication reloads the entry. |
| Sign-in answer without access token | Error with code 200. The poll fails. | The next poll signs in again. |
| Shared path fails (home systems or their device lists) | Only own devices are polled. One info log entry. | The shared path is paused for 600 s. Until the cache expires (3600 s) the last shared device list is used. Recovery is logged once. |
| Account/HEMS discovery omits a known device | The coordinator keeps or recovers the supported device ID from the in-memory list and Home Assistant device registry. It tries direct read-only `meter_detail` or `solarFlow_detail`. | Values update if direct detail access succeeds. Existing values are held for at most 120 s if detail access fails. |
| Detail request for one device fails | Its last values are kept for at most 120 s. Other devices update normally. | The next successful detail request. After 120 s the device's entities are unavailable. |
| Unexpected structure in one device's answer | As above. One warning per device, naming only the exception type. | The next successful answer of that device. |
| Unexpected items in the consumer device list | Items without the expected keys are skipped silently. | The next poll. |
| Cloud poll fails while live MQTT values keep arriving | Live values are stored, but entities stay unavailable because the last poll failed. | The next successful poll. |
| MQTT broker refuses the connection or is unreachable | Polling continues. Refusals are logged at debug level only. | paho retries with a delay between 1 s and 300 s. |
| MQTT feed cannot start | One warning per poll. Polling continues. | The next poll tries again. |
| MQTT message is not JSON or not a JSON object | Message ignored (debug log). | Not needed. |
| Live value older than 120 s | Not shown. The cloud value is used if there is one. Live-only SolarFlow entities become unavailable. | The next live message. |
| Sign-in answer without usable broker data, or broker password cannot be decrypted | No feed. Cloud polling only. | Broker data is read again at the next sign-in. |
| Region URL in the sign-in answer is not HTTPS | The default base URL is used. | Not needed. |
| Config flow takes longer than 65 s | Error `cannot_connect`. | The user submits the form again. |
| Bundled app key cannot be parsed | Setup error (`ConfigEntryError`). | Update the integration or report the issue. |

If the device list cannot be read, the devices become unavailable at once (Home Assistant default). The hold time of 120 s applies only to a failing detail request of one device.

## 5. Data semantics and status model

Each measurement has one of three evidence statuses. The status is set per field in `client/mapping.py`.

| Status | Meaning | Entity created enabled |
|---|---|---|
| `verified` | Compared with a value shown in the Zendure app. | yes |
| `derived` | Follows from the payload structure or from a consistent measurement. Not compared with the app. | yes |
| `hypothesis` | Plausible from a field name or label. Not validated. | no |

Rules:

- The status is exposed as the entity attribute `evidence_status`.
- Hypothesis entities are created disabled (`entity_registry_enabled_default`, `sensor.py`). Their display name carries an unverified marker in each language: "(unverified)", "(unbestätigt)", "(non vérifié)" or "(no verificado)". The battery power sum is the one exception: its name states the sign convention ("positive = charging") and has no marker.
- Entities keep their key and unique ID (`<deviceId>_<key>`) when a display name changes.
- A measurement whose value is `None` makes the entity available with the state "unknown". A missing measurement makes it unavailable.
- Battery direction: flow A (`outputPackPower`) is charge power, verified against one app value. Flow B (`packInputPower`) is discharge power, derived. Their difference is a hypothesis. Details: [entity-catalog.md](entity-catalog.md).
- The status of each field, with its reason, is listed in [entity-catalog.md](entity-catalog.md). The evidence behind each status is in [FINDINGS.md](FINDINGS.md).

### Measurements

| Date | Measurement | Result |
|---|---|---|
| 2026-12-10 | SolarFlow: 600 s MQTT series (69 messages) and 11 Home Assistant samples at 60 s intervals | One output event of about 25 s at about 800 W. All other fields constant or zero. No charging and no sunshine observed. |
| 2026-12-10 | Smart meter: power integrated over 603 s against the energy counter | 2255 Wh integrated, 2141 Wh counter increase: deviation about -5 %. |
| 2026-12-10 | Local run of the repository test suite | 131 tests passed. Ruff check and format check clean. |
| not recorded | Charging, compared with the app | 11 W, status verified. Source: [entity-catalog.md](entity-catalog.md). |
| not recorded | Discharge event | About 799 W with a voltage drop. Flow B matched; the state of charge rose in the same minute. |
| not recorded | Daily energy counter during a 10-minute discharge | 0.57 Wh, not equal to the app's daily balance. Status hypothesis. |

## 6. Quality gates

### Continuous integration

| Job | Workflow | Checks |
|---|---|---|
| lint | `tests.yml` | `ruff check` and `ruff format --check` on `custom_components`, `tests` and `tests_ha`. Python 3.14. |
| test | `tests.yml` | `pytest`, which runs both suites. Python 3.14 on Ubuntu. |
| HACS validation | `hacs.yml` | HACS action (category integration) on push, on pull request and weekly. Skipped for private repositories. |
| release | `release.yml` | Zip release for version tags `v*`. German release notes are appended from `CHANGELOG.de.md`. |

The workflows contain no mypy step and no coverage threshold.

### Test types

- **Library tests (`tests/`)** load `client/` directly, without Home Assistant. Network sockets are disabled with `pytest-socket`. The API test module re-enables the loopback address only for a local test server.
- **Integration tests (`tests_ha/`)** use the Home Assistant test harness `pytest-homeassistant-custom-component` (version range `>=0.13.375,<0.14`, file `requirements-test.txt`). According to [development-notes.md](development-notes.md), the harness needs Linux or WSL because it uses `fcntl`.

### Minimum requirements for a change

- Lint and tests pass in CI.
- Documentation and CHANGELOG are updated in every language version the repository has.
- No account data, device identifiers, serial numbers, tokens, passwords or private keys in code, documentation, tests or logs. The bundled public app RSA key is the documented protocol-key exception.

## 7. Rejected options

- **A second data path outside the Zendure cloud.** Rejected. The integration reads only the Zendure cloud (HTTP and cloud MQTT). Other paths are not implemented, and the roadmap places device control outside this integration.
- **Polling only through MQTT.** Rejected. The live feed maps three smart meter values and two SolarFlow fields (`map_mqtt_report`, `map_mqtt_energy`). All other entities need the HTTP detail. Live messages also have gaps, so the poll is the complete source.
- **`async_set_updated_data` for each MQTT message.** Rejected. It restarts the 60 s poll timer on every message, so frequent messages would delay the cloud poll.
- **Signing in on every poll.** Rejected. One session per account is observed (see [API.md](API.md), section 7). Each sign-in would replace the session, and the app would be signed out at every poll.
- **Keeping old values without an age limit.** Rejected. Stale values would look current, and automations would act on them. Limits: 120 s for detail values, 120 s for live values.
- **Keeping guest values as current while the shared path is down.** Rejected. Guest devices stay in the device list, so their details are still requested. Their values are held for at most 120 s after a failed detail request, then they become unavailable.
- **Retrying the shared path at every poll after a failure.** Rejected. The shared part is optional. The code pauses it for 600 s, so a failing shared path adds no requests every minute.
- **Swapping the battery flow fields without a measurement.** Rejected. One discharge event contradicts itself on the flow values, and a swap would change values and automations without a supporting measurement.
- **Renaming entity keys.** Rejected. Keys form the unique IDs (`<deviceId>_<key>`). A rename creates new entities and orphans the existing ones with their history. Display names may change; keys may not.

## 8. Known limits and open items

- **Battery direction.** Charging from PV surplus or the grid, and discharge under a known load, are not compared with the app. See the open points in [entity-catalog.md](entity-catalog.md).
- **PV channels.** All PV values were zero in the data so far (December). The channel assignment is not validated.
- **Daily energy.** `todayEnergy` does not match the app's daily balance. Status hypothesis.
- **Daily meter counters.** The reset at UTC midnight was live-verified on 13 and 14 December 2026. Grid import and export totals use `TOTAL` with `last_reset = 00:00 UTC`; existing negative long-term statistics are not retroactively rewritten. A cumulative value such as `19859 kWh` equals `19.859 MWh` and represents lifetime counter basis, not today's or this year's consumption.
- **Output limit.** The value changed between tests; the cause is not known.
- **Live values.** The direction of the live SolarFlow values is not validated.
- **Guest and shared access.** Verified by a maintainer test on a live instance, not reproducible from the repository.
- **Sessions.** One active session per account is observed in tests. Not verified independently.
- **MQTT transport.** Plain TCP port 1883 remains the compatibility default. Port 8883 is opt-in and preflights the allowed Zendure hosts, pinned private RootCA, leaf/issuer validity and RSA signatures. Paho also requires a chain signed by the pinned RootCA; public hostname matching is disabled because the live certificate has no public DNS SAN. The session token is the MQTT client ID.
- **Shared path paging.** Only the first page of home systems (50 entries) is read.
- **Rejected token in the shared path.** It is handled as a shared-path failure (pause), not as a sign-in trigger.
- **Non-JSON answer to the consumer device list.** Reported as "not reachable".
- **Empty device list.** Accepted as a valid result. All entities become unavailable until a list with devices arrives.
- **Late live messages.** A message handed over before a feed stop can still be applied afterwards. It is visible for at most 120 s. Found by code reading; not reproduced.
- **Repeated feed start warnings.** A feed that cannot start logs one warning per poll.

## Related documents

- [API.md](API.md): cloud endpoints, fields, MQTT broker, sessions.
- [entity-catalog.md](entity-catalog.md): field-by-field status and reasons for the SolarFlow 800 Pro2.
- [FINDINGS.md](FINDINGS.md): evidence and measurement log for the data.
