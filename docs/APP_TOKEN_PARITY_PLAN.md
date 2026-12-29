# Authorization Cloud Key / App-Token Replacement Parity Plan

> **Historical evidence:** This page records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only.

> English primary version: [APP_TOKEN_PARITY_PLAN.md](APP_TOKEN_PARITY_PLAN.md) · German: [APP_TOKEN_PARITY_PLAN.de.md](APP_TOKEN_PARITY_PLAN.de.md)
>
> Status: **investigation complete; live discovery/MQTT verified, HTTP replacement parity empirically rejected**
> Date: 2026-12-15
> Evidence: public source analysis, repository source and authorized live tests; no secret values are retained in this repository.

## 1. Objective

Determine whether the Zendure **Authorization Cloud Key** can replace the account/password session for every currently implemented cloud feature:

- polling and device details;
- MQTT live values;
- own and shared/guest discovery;
- reauthentication and reconfiguration;
- session expiry and refresh behavior;
- Energy Store persistence;
- diagnostics and secret redaction;
- existing password-login compatibility.

This is not an OAuth migration. The App-Token, HTTP session `accessToken`, MQTT broker credentials and device tokens are separate credential classes.

## 2. Conclusion

**The App-Token is not verified as a replacement for password login.** Live verification confirms discovery/MQTT success and rejects HTTP bearer/detail parity.

Public, statically supported behavior is consistent:

1. the App-Token is a Base64 string representing `<regional-api-url>.<appKey>`;
2. `/api/ha/deviceList` is a signed request using `timestamp`, `nonce`, `clientid=zenHa` and SHA-1;
3. it returns `deviceList` and `mqtt` data;
4. it does not produce a password-login `accessToken` or the `serverNodeUrl`, `iotUrl`, `iotUserName` and encrypted `iotPassword` login response;
5. independent integrations use this path mainly for discovery, MQTT live telemetry and optional local zenSDK fallback;
6. no public source establishes expiry, refresh, revocation or a refresh endpoint for this App-Token.

Therefore:

- **Do not implement a direct App-Token-to-`auth/app/token` conversion.**
- **Do not send the App-Token as `Blade-Auth` as an assumption.**
- **Do not claim complete HTTP polling parity.**
- Password login remains the production and compatibility path until a live, authorized contract is captured.

## 3. Evidence Matrix

| Area | Static evidence | Live evidence | Result |
|---|---|---|---|
| App-Token format | `/api/ha/deviceList` implementations agree on Base64 `<url>.<appKey>` | No real token | Accepted format, not authorization semantics |
| Device discovery | Public `deviceList` implementations | No real account | Supported as an alternative path |
| MQTT live values | Public `mqtt` credential handling | No real broker | Supported as an integration feature, TLS/expiry unresolved |
| HTTP details | Password login provides existing detail endpoints | No comparative live test | Not verified from App-Token |
| Shared/guest | Owner/subaccount behavior is public but inconsistent | No guest test | Conditional; verify by redacted live capture |
| Reauth | Public integrations recreate the discovery connection | No expiry test | Reconfigure-only behavior not verified |
| Refresh/expiry | No public contract found | No live test | Blocked |
| Broker credentials | Present in public HA response handling | No real broker | Unverified across firmware/regions |

## 4. Live Verification Gate

Implementation may proceed only after all Gate A requirements are met by an authorized maintainer with redacted test data.

### Gate A: contract capture

Record only synthetic/field-redacted values:

1. App-Token token format and decoding result.
2. Exact `/api/ha/deviceList` request and response envelope.
3. `deviceList` fields needed for `DeviceRef`.
4. `mqtt` fields, broker host/port, TLS support and topic names.
5. Whether `accessToken`, `userId`, `serverNodeUrl`, `iotUrl`, `iotUserName` or `iotPassword` are returned elsewhere.
6. Whether HTTP detail endpoints accept the App-Token directly or require a separate session.
7. Whether any endpoint returns a refresh token or expiry timestamp.
8. Actual HTTP, JSON and MQTT rejection behavior for an invalid, stale and revoked token.

### Gate B: parity matrix

Run against a dedicated test account and shared/guest account:

| Test | Password method | App-Token method | Required result |
|---|---|---|---|
| Own-device discovery | existing | new | same supported device IDs |
| Shared-device discovery | existing | new | same shared device IDs or explicit unsupported fallback |
| Meter HTTP detail | existing | test | equivalent fields or documented MQTT-only fallback |
| SolarFlow HTTP detail | existing | test | equivalent fields or documented MQTT/local fallback |
| MQTT live values | existing | new | equivalent route, payload and reconnect behavior |
| MQTT TLS/TCP | existing | new | server-supported transport only |
| Reauth | password accepted/failed | token accepted/failed | correct repair/reconfigure flow |
| Reconfigure | account/password | token replacement/method switch | same entry and account ID |
| Device removal | existing | new | stale devices removed consistently |
| Energy Store | existing | new | totals survive reload/login change |
| Diagnostics | existing | new | no credentials or identifiers |
| Expiry | existing 401/repair | token expiry/revocation | defined and tested behavior |

No live capture may contain account names, serial numbers, full tokens, passwords or broker secrets in logs or repository files.

## 5. Exact Implementation Plan

### Phase 0: contract freeze

- Add Gate A evidence to `docs/API.md` and `docs/FINDINGS.md`.
- Update the status of the public and App-Token paths.
- Decide whether the second path is sessionful HTTP, MQTT-only, or hybrid.
- Do not add speculative grant types or bearer headers.

### Phase 1: client abstraction

Add separate login operations while preserving the current password API:

- `login(account, password)` remains unchanged.
- `login_app_token(app_token)` exists only after the live contract is known.
- Keep an explicit authentication kind instead of inferring it from field presence.
- Return a typed session result with optional fields; no optional field becomes an implicit credential.
- Add separate parsing for App-Token Base64 and `/api/ha/deviceList` signing.

Representative data fields:

- login method: `password` or `app_token`;
- app token: secret, stored and redacted;
- session token: optional;
- stable account/user ID: optional, but required for duplicate/account checks;
- region base URL: optional;
- broker credentials: optional;
- expiry: optional and server-verified.

### Phase 2: config flow

- Initial setup asks for a login method.
- Password mode asks account/password only.
- App-Token mode asks the token only unless Gate A proves otherwise.
- Reauthentication shows password or token according to the entry.
- Reconfiguration supports account/password and token replacement/method switch.
- Preserve existing Entry v2 compatibility and legacy app-key migration.
- Refuse account changes unless the stable account ID is known and matches.

### Phase 3: discovery, polling and MQTT

- Reuse own/shared merging and duplicate protection only after the session source is known.
- Keep Shared 600-second retry and 3600-second cache semantics if the App-Token path exposes the same shared API.
- Keep MQTT as optional; no MQTT start may be derived from missing fields.
- If only `/api/ha/deviceList` and MQTT are supported, implement a real MQTT/zenSDK fallback rather than claiming HTTP parity.
- If HTTP details accept the App-Token session, reuse existing detail paths and 401 handling.

### Phase 4: lifecycle

- App-Token invalidation triggers the method-specific reauth repair.
- The live feed is stopped before a rejected or revoked session is reused.
- Login generation changes restart subscriptions.
- A second 401 attempt must not switch to a password reauth for an App-Token entry.
- No refresh is added without a server-provided expiry and refresh contract.
- Energy totals are not reset on login-method change or reload.

### Phase 5: diagnostics and security

Redact:

- account;
- password;
- App-Token;
- session/access token;
- MQTT username/password;
- user ID and stable account identifier;
- title and device identifiers.

Diagnostics may expose only booleans or categories such as:

- login method;
- token present/not present;
- MQTT available/unavailable;
- session rejected/not rejected;
- device count range or count.

### Phase 6: tests

Library tests:

- App-Token decoding and malformed-token cases.
- signed `/api/ha/deviceList` request fixture.
- response envelope and device parsing.
- optional credential handling.
- invalid/stale/revoked/expired response classes.
- no secrets in exception strings or representations.

Home Assistant tests:

- setup, reconfigure and reauth for both methods;
- wrong account/stable ID handling;
- shared device discovery and cache;
- MQTT start/stop/reconnect;
- energy store persistence;
- diagnostic redaction;
- translation key parity in all repository languages.

Required quality gates:

- Ruff check and format clean;
- library suite green;
- Home Assistant suite green in Linux/WSL;
- no live secret, serial or account value in fixtures;
- current password method remains green.

## 6. Files Likely to Change

- `const.py`
- `client/api.py`
- `client/mqtt_live.py`
- `config_flow.py`
- `coordinator.py`
- `diagnostics.py`
- `repairs.py`
- `strings.json`
- `translations/en.json`, `translations/de.json`, `translations/fr.json`, `translations/es.json`
- `tests/test_api.py`
- `tests/test_mqtt_live.py`
- `tests_ha/test_integration.py`
- `tests_ha/test_repairs.py`
- `tests_ha/test_mqtt_integration.py`
- `tests_ha/test_outages.py`
- `tests_ha/test_energy_sensors.py`
- `tests_ha/test_translations.py`
- `docs/API.md` and translations
- `docs/ENGINEERING.md` and translations
- `README.md` and translations
- `CHANGELOG.md` and translations

## 7. Release Acceptance

Release as full replacement parity only if all conditions hold:

1. App-Token setup is live-verifiable with a dedicated test account.
2. App-Token session exposes every HTTP detail currently polled.
3. MQTT credentials and reconnect behavior are live-verifiable.
4. Own and shared/guest devices are verified for at least one real shared case.
5. Reauth/Reconfigure includes expiry and revocation behavior.
6. No password is required or stored for App-Token entries.
7. Password entries remain bit-for-bit behavior-compatible.
8. Energy Store, diagnostics and duplicate-device protection pass tests.
9. No private paths, tokens, serial numbers or account values appear in sources or public history.

If these conditions fail, release only as a clearly named App-Token MQTT/Discovery mode, with HTTP or local fallback documented as a separate capability.

## 8. Optimized Autonomous LLM Prompt

```text
ROLE
You are a senior integration engineer and independent Zendure API investigator.

MISSION
Verify whether the Zendure Authorization Cloud Key/App-Token can replace the existing account/password session without losing any implemented feature. Work autonomously, but never implement or infer a server contract that is not supported by source or a redacted live response.

CONSTRAINTS
- Distinguish public RSA app key, Authorization Cloud Key/App-Token, login accessToken, broker credentials and device tokens.
- Do not use real secrets, account data or serial numbers.
- Do not publish issues, comments, PRs, reviews or releases.
- Preserve the password login path and all existing behavior.
- Mark every statement as statically verified, locally tested, live verified or unverified.
- Stop before implementation if the server contract, expiry or refresh behavior is not established.

EXECUTION PLAN
1. Read repository instructions, architecture, tests and public/closed project context.
2. Inventory every current feature and every login/config flow dependency.
3. Separate public documentation from source-backed and live-backed evidence.
4. Verify the App-Token Base64 format and signed `/api/ha/deviceList` contract.
5. Search whether this path provides accessToken, userId, HTTP detail access or MQTT credentials.
6. Create a redacted live-test matrix with dedicated accounts for owner and shared/guest access.
7. Test setup, polling, MQTT, reauth, reconfigure, expiry, revocation, shared devices, Energy Store and diagnostics.
8. Update exact file/test/change lists only after evidence is complete.
9. Implement only the verified mode; no speculative fallbacks or hidden assumptions.
10. Run lint, library tests and Linux/WSL Home Assistant tests.
11. Update primary English and complete German, French and Spanish documentation.

DELIVERABLES
- evidence-grade conclusion;
- Gate A/B live verification matrix;
- exact implementation plan;
- changed-file list;
- test and acceptance criteria;
- redacted test evidence;
- explicit blockers and unverified items.

STOP CONDITIONS
- no authorized live test data;
- server behavior differs from public source;
- app token does not supply required HTTP/MQTT/identity fields;
- expiry or refresh semantics remain unknown;
- implementation would break password compatibility.

SUCCESS CRITERION
Only claim full replacement parity after live, redacted verification of every item in the matrix. Otherwise label the implementation as discovery/MQTT or partial parity and document the exact boundary.
```
