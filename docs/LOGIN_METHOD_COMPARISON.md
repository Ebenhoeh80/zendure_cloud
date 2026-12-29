# Zendure Login-Method Comparison: User/Password vs. App-Token

> **Historical evidence:** This page records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only.

> English primary version: [LOGIN_METHOD_COMPARISON.md](LOGIN_METHOD_COMPARISON.md) · German: [LOGIN_METHOD_COMPARISON.de.md](LOGIN_METHOD_COMPARISON.de.md)
>
> Status: **Empirical live comparison, 2026-12-15**
> Evidence: authorized Zendure test credentials in Bitwarden; no secret values are included here.
> Terminology: App-Token means the Zendure **Authorization Cloud Key**, not the public RSA app key or a password-login `accessToken`.

## Summary

| Method | Discovery | HTTP polling/detail | MQTT live values | Reauth/Reconfigure | Evidence |
|---|---|---|---|---|---|
| **User/password** | Own and shared device discovery through existing HTTP paths | **Verified live** for the tested meter and SolarFlow IDs | **Verified live** with broker credentials returned by login | Implemented in source and Home Assistant tests | Live-verified, locally tested |
| **Authorization Cloud Key/App-Token** | **Verified live** through `/api/ha/deviceList` | **Rejected live** as bearer/session: own/shared lists and tested detail calls returned payload `code=401` | **Verified live**; the route supplied broker credentials and broker connection succeeded | Not implemented in this integration | Live-verified partially |

**Bottom line:** The App-Token can support a discovery/MQTT integration path, but it is not an HTTP-session replacement for the existing Zendure integration.

## Detailed Comparison

| Area | User/password login | Authorization Cloud Key/App-Token | Result and evidence |
|---|---|---|---|
| **User input** | Account and password | Authorization Cloud Key copied from the Zendure app | Password is implemented; App-Token support is absent. Static source: `config_flow.py:95-179`. |
| **Credential meaning** | Account credential used to create a server session | Base64 HA/API authorization token containing a regional API URL and appKey | Both must remain separate; neither is the public RSA protocol key. Live-verified App-Token format. |
| **Authentication request** | `POST auth/app/token` with `grantType=password`, `appType=Android`, account, password and empty tenant | `POST <region>/api/ha/deviceList` with signed HA headers and `appKey` body | Password live: HTTP 200, `code=200`, `success=true`. App-Token live: same success envelope. Static: `client/api.py:185-211`. |
| **Session identifier** | Login returns `accessToken` | `/api/ha/deviceList` returns device and MQTT data, not a password-login session response | Password live fields included `accessToken`, `serverNodeUrl`, `userId`, `iotUrl`, `iotUserName`, `iotPassword`. App-Token route did not establish an HTTP session. Live-verified. |
| **Bearer authentication** | `Blade-Auth: bearer <accessToken>` | App-Token/full token and appKey were tested as bearer values | Password own/shared/detail calls succeeded. App-Token and appKey bearer calls returned payload `code=401`. Live-verified. |
| **Own-device discovery** | Own consumer list: 2 devices live in the test account | `/api/ha/deviceList`: 1 device live | Both paths work but counts do not establish full device parity. Live-verified. |
| **Shared/guest discovery** | Shared home-system list: 1 system and 2 shared devices live | Discovery overlap existed, but shared/guest account parity was not tested | Password shared path is implemented and live-verified. App-Token guest completeness is unverified. Static: `client/api.py:255-283`. |
| **Meter HTTP detail** | `device/ct/circuit/detail` returned `code=200` and data | The tested App-Token bearer call returned `code=401` | HTTP parity rejected live. |
| **SolarFlow HTTP detail** | `device/solarFlow/detail` returned `code=200` and data | The tested App-Token bearer call returned `code=401` | HTTP parity rejected live. |
| **Cloud MQTT** | Broker host, user, encrypted password and client ID from login data | `/api/ha/deviceList` supplied `clientId`, `url`, `username` and `password` | Both broker connections succeeded live with MQTT return code 0. Plain TCP/port 1883 was used; TLS was not established. |
| **Broker password handling** | Broker password decrypted with the public RSA protocol mechanism | Broker password came directly in the discovery MQTT object | Password decryption verified live. App-Token MQTT credential handling is live-verified only for this account/route. |
| **Polling interval** | Existing coordinator polls every 60 seconds by default; configurable | No App-Token coordinator path exists | Password path implemented and locally tested. App-Token polling remains unimplemented. Static: coordinator/config options. |
| **Invalid credential behavior** | `AuthError`/401 handling; bad password leads to reauth repair | Synthetic invalid appKey yielded HTTP 200, payload `code=200`, `success=true`, zero devices and no MQTT | These are different server behaviors. Invalid App-Key must not be folded into password reauth semantics without an explicit live contract. |
| **Reauth** | Password reauth asks for the password and reloads the entry | No App-Token reauth step exists | Password source and tests exist. App-Token reauth is unimplemented and unverified. |
| **Reconfigure** | Account/password can be changed and legacy key compatibility is preserved | No App-Token/method-switch reconfigure exists | Password reconfigure is implemented; App-Token reconfigure is unverified. |
| **Stable account ID** | Password login provides `userId`, used for entry identity | The live discovery response did not establish a password-session `userId`/account identity contract | App-Token duplicate/account checks remain unverified. |
| **Own/shared cache behavior** | 600-second shared retry and 3600-second cache exist | No corresponding App-Token implementation | Static password behavior; App-Token behavior not implemented. |
| **Expiry** | Password session expiry/rejection is handled through 401/re-login/re-auth repair | No fixed App-Token lifetime or expiry field was live-verified | Unverified for both beyond normal 401 behavior; App-Token refresh is unverified. |
| **Revocation** | Password/session revocation is covered only by 401 behavior | No App-Token revoke endpoint or live revoke test | Unverified. |
| **Energy Store** | Existing totals survive coordinator reload because the Store is entry-bound | Not changed by login method in source; no App-Token live test | Static and out of scope for credential comparison. |
| **Diagnostics** | Account, password and IDs are redacted | App-Token would add a token field and account/MQTT credentials that must be redacted | Password diagnostics exist; App-Token redaction is not implemented. |
| **Compatibility** | Full existing integration behavior | App-Token cannot replace this implementation without a new discovery/MQTT/HTTP contract | Password remains the default production path. |

## Live Counts and Matching

The comparison test used no secret-bearing readback:

| Measure | Live value |
|---|---:|
| Password login | 200, `code=200`, `success=true` |
| Password login fields | `accessToken`, `serverNodeUrl`, `userId`, `iotUrl`, `iotUserName`, `iotPassword` present |
| Password own devices | 2 |
| Password shared systems | 1 |
| Password shared devices | 2 |
| App-Token `/api/ha/deviceList` devices | 1 |
| App-Token devices overlapping password own set | 1 |
| App-Token devices overlapping password shared set | 1 |
| App-Token own-list bearer test | Payload `code=401` |
| App-Token shared-list bearer test | Payload `code=401` |
| App-Token meter/SolarFlow detail bearer test | Payload `code=401` |
| Password meter/SolarFlow detail test | Payload `code=200` with `data` |
| App-Token MQTT broker return code | 0 |
| Password MQTT broker return code | 0 |

## Decision Matrix

| Requirement for full replacement | Password method | App-Token method | Full replacement? |
|---|---|---|---|
| Account/session login | Yes, live and source-supported | No HTTP session established | **No** |
| Own-device HTTP discovery | Yes | Discovery route exists, but not the existing bearer HTTP path | **Partial** |
| Shared-device HTTP discovery | Yes | Shared bearer path returned `401`; guest not tested | **No** |
| Meter HTTP detail | Yes | `401` | **No** |
| SolarFlow HTTP detail | Yes | `401` | **No** |
| MQTT live values | Yes | Yes, live broker connection | **Yes, partly** |
| Reauth | Yes | No App-Token implementation | **No** |
| Reconfigure | Yes | No App-Token implementation | **No** |
| Expiry/refresh/revoke | 401 session behavior only; no full refresh contract tested | Unverified | **No** |
| Energy Store/diagnostics compatibility | Existing | Not implemented as App-Token-specific contract | **Not verified** |

## Safe Implementation Boundary

1. Keep account/password login as the default and backward-compatible path.
2. Do not send the Authorization Cloud Key or its appKey as `Blade-Auth` for existing HTTP detail calls.
3. Treat App-Token discovery/MQTT as a separate integration mode only if a future implementation is designed explicitly.
4. Do not claim full Shared/Guest parity from discovery overlap.
5. Do not invent App-Token expiry, refresh or revoke behavior.
6. Re-authenticate and reconfigure by password until a server-verified App-Token lifecycle exists.

## Evidence Sources

- Live authorized 2026-12-15 Bitwarden test: summarized only as field presence, counts and result codes.
- `docs/APP_TOKEN_EMPIRICAL_VERIFICATION.md`
- `docs/APP_TOKEN_PARITY_PLAN.md`
- `custom_components/zendure_cloud/client/api.py`
- `custom_components/zendure_cloud/config_flow.py`
- `custom_components/zendure_cloud/client/mqtt_live.py`
- `custom_components/zendure_cloud/coordinator.py`
- `custom_components/zendure_cloud/diagnostics.py`
