# Empirical Verification of Authorization Cloud Key Replacement Parity

> **Historical evidence:** This page records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only.

> English primary version: [APP_TOKEN_EMPIRICAL_VERIFICATION.md](APP_TOKEN_EMPIRICAL_VERIFICATION.md) · German: [APP_TOKEN_EMPIRICAL_VERIFICATION.de.md](APP_TOKEN_EMPIRICAL_VERIFICATION.de.md)
>
> Comparison: [LOGIN_METHOD_COMPARISON.md](LOGIN_METHOD_COMPARISON.md) · [LOGIN_METHOD_COMPARISON.de.md](LOGIN_METHOD_COMPARISON.de.md)
>
> Entity comparison: [ENTITY_LOGIN_COMPARISON.md](ENTITY_LOGIN_COMPARISON.md) · [ENTITY_LOGIN_COMPARISON.de.md](ENTITY_LOGIN_COMPARISON.de.md)

Status: **live-verified partially, full replacement parity rejected**
Date: 2026-12-15
Credential source: authorized Bitwarden test item
Evidence level: live-verified by a maintainer against the Zendure cloud, with no secret values retained in repository files.

## Executive Conclusion

The statement:

> **Eine vollständige Ersatzparität ist nicht belegt**

is now empirically supported, not only a negative inference from missing source code.

The live test proved:

- The Authorization Cloud Key/App-Token successfully calls `/api/ha/deviceList`.
- The route returns devices and MQTT credentials.
- Cloud MQTT accepts both App-Token-route and password-route broker credentials.
- Password login returns `accessToken`, `serverNodeUrl`, `iotUrl`, `iotUserName` and `iotPassword`.
- App-Token credentials are rejected by the existing HTTP own-device, shared-device and detail endpoints.
- Password-session HTTP detail endpoints return real data for the tested own devices.
- A synthetic invalid App-Key is accepted by the HTTP envelope and reported as `code=200`, `success=true`, with an empty `deviceList` and no MQTT object.

This proves partial App-Token capability: discovery and MQTT can work. It does not prove an HTTP-session replacement.

## Live Evidence Matrix

| Capability | Result | Evidence level |
|---|---|---|
| App-Token format | Decoded as HTTPS URL plus appKey; the live route accepted the format | Live-verified |
| `/api/ha/deviceList` | HTTP 200, `code=200`, `success=true`, one device, MQTT object present | Live-verified |
| Repeated App-Token discovery after password login | HTTP 200, `code=200`, `success=true`, one device | Live-verified |
| App-Token MQTT broker | Connected successfully, return code 0, no TLS in this test | Live-verified |
| Password login | HTTP 200, `code=200`, `success=true`; all expected session/IoT fields present | Live-verified |
| Password MQTT broker | Decrypted broker password successfully; broker returned return code 0 | Live-verified |
| Password own-device polling | Two own devices returned | Live-verified |
| Password shared-device polling | One system and two shared devices returned | Live-verified |
| App-Token own-device discovery | One device returned by `/api/ha/deviceList` | Live-verified |
| App-Token identity overlap | One App-Token device overlapped the password own set and the password shared set | Live-verified |
| App-Token as bearer on own list | HTTP 200 envelope, payload `code=401`, `success=false` | Live-verified |
| App-Token as bearer on shared list | HTTP 200 envelope, payload `code=401`, `success=false` | Live-verified |
| App-Token as bearer on SolarFlow/meter details | Payload `code=401` for both tested numeric device IDs | Live-verified |
| Password-session detail polling | HTTP 200, payload `code=200`, `data` present for tested IDs | Live-verified |
| Invalid App-Key | HTTP 200, `code=200`, `success=true`, zero devices, no MQTT | Live-verified |
| Expiry, revocation and refresh | No expiry/refresh response or live lifetime boundary established | Unverified |
| Separate guest-account parity | Only the authorized main test account was tested | Unverified |
| Reauth and Reconfigure | Password flows exist in source; App-Token flows do not exist | Static plus live HTTP evidence |
| Energy Store and diagnostics | Login-independent or not yet changed for App-Token | Static |

## Why The Negative Statement Is Empirically Sound

A full replacement would require at least these server behaviors:

1. the App-Token to initialize a usable HTTP session;
2. existing `/productModule/device/query...`, `/hems/...` and device-detail endpoints to accept it;
3. MQTT credentials or an equivalent live route;
4. own/shared/guest discovery to match the password account;
5. reauth/reconfigure/revoke/expiry behavior;
6. Password entries remain fully compatible.

The live test disproved point 2:

- App-Token full token as bearer: own/shared list and detail calls return `code=401`.
- App-Key as bearer: same `code=401` on own/shared list.
- Password `accessToken`: device details return `code=200` and `data` objects.

The live test also showed that invalid App-Key handling is not an authentication error. It is an empty successful discovery response. This must not be folded into Reauth behavior without explicit server-contract tests.

## Partial Capabilities Verified

### Discovery

`/api/ha/deviceList` returned one device for the authorized test account. Password login returned two own devices and two shared devices. The sets are not complete enough for a blanket parity claim, but one App-Token device matched at least one password own/shared identity.

### MQTT

App-Token discovery supplied `clientId`, `url`, `username` and `password`. The broker accepted a read-only connection with return code 0.

Password discovery supplied `iotUrl`, `iotUserName`, `iotPassword` and `accessToken`. Broker password decryption succeeded and the broker accepted the connection with return code 0.

Both routes support live MQTT in this test. The transport was plain TCP/port 1883; no TLS result was established.

### Shared/Guest

Password polling discovered one shared system and two shared devices. App-Token discovery returned one device and had overlap with the password own/shared sets. A separate guest account was not tested; guest parity remains unproven.

## Remaining Blockers

The following are still not fully verified even after the live test:

- fixed App-Token lifetime;
- server-side expiry timestamp or refresh mechanism;
- automatic App-Token revocation semantics;
- a Reauth flow specific to expired/revoked App-Tokens;
- App-Token acceptance by existing HTTP detail endpoints;
- complete guest/secondary-account parity;
- device discovery parity beyond the tested account;
- TLS support for MQTT;
- server behavior after extended account inactivity or token rotation.

## Implementation Decision

Do not implement the App-Token as a replacement for `ZendureApi.login(account, password)` yet.

The verified implementation boundary is:

- keep password login as the default and compatibility path;
- treat `/api/ha/deviceList` as a separate discovery/MQTT feature only;
- do not send the App-Token as `Blade-Auth` and call existing HTTP detail endpoints;
- do not claim shared/guest parity;
- do not invent expiry or refresh behavior;
- add App-Token Reauth/Reconfigure and diagnostics only after explicit live contract tests.

## Optimized Autonomous LLM Prompt

```text
ROLE
You are a senior Zendure integration investigator. You work autonomously, produce evidence-grade conclusions, and never infer an API contract that is not directly supported.

MISSION
Empirically verify whether the Zendure Authorization Cloud Key/App-Token can replace account/password login for every implemented capability: polling, HTTP detail endpoints, MQTT, own/shared/guest discovery, reauth/reconfigure, expiry/revocation/refresh, Energy Store and diagnostics.

AUTHORIZATION
Use only credentials or test accounts explicitly authorized for the session. Use Bitwarden or the approved secret manager only to retrieve the minimum required synthetic or test credential. Never output, log, commit or include secret values, full account names, serial numbers or private paths.

EVIDENCE RULE
For every statement label it exactly as one of:
- source-verified
- statically verified
- locally tested
- live-verified
- unverified

STOP CONDITION
Stop implementation as soon as a live test disproves HTTP session parity or server expiry/refresh/guest semantics. A Discovery/MQTT success is not HTTP parity.

EXECUTION PLAN
1. Read local project instructions, branch state, working tree and recent project context.
2. Inventory password login, HTTP endpoints, MQTT, shared/guest logic, reauth/reconfigure, Energy Store and diagnostics.
3. Retrieve only the authorized Zendure test App-Token and account credential.
4. Verify Base64/region format in memory and perform no secret-bearing readback.
5. Call `/api/ha/deviceList` with its signed HA protocol.
6. Call password login and capture only field names and presence booleans.
7. Compare own/shared device identity sets using in-memory normalized identifiers.
8. Test the App-Token, appKey and password accessToken as bearer tokens against own-list, shared-list and detail endpoints.
9. Connect to the App-Token MQTT broker and password MQTT broker without publish or wildcard data collection.
10. Test a synthetic invalid appKey and distinguish HTTP error, payload code and empty-discovery semantics.
11. Repeat discovery after password login to check session interaction.
12. Test expiry/revoke/refresh only if a server-visible contract exists; otherwise mark it unverified.
13. Run local library and Linux/WSL Home Assistant suites.
14. Update English and German evidence documents; update other repository language variants if the roadmap changes.

OUTPUT REQUIREMENTS
- exact live request classes and result classes;
- secret-free evidence matrix;
- exact matching and mismatch counts;
- HTTP 401/empty-list/empty-MQTT distinctions;
- MQTT transport and return-code evidence;
- explicit blockers and unverified items;
- implementation boundary and next gates.

ACCEPTANCE RULE
Claim full replacement parity only if live tests prove every capability below:
- HTTP own/shared/guest discovery;
- HTTP detail endpoints;
- MQTT live route;
- reauth/reconfigure;
- expiry/revoke/refresh;
- Energy Store;
- diagnostics;
- password compatibility.

If any one fails, state the exact partial capability and do not promote the feature to full replacement parity.
```
