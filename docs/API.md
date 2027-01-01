# Zendure cloud API as used by the integration

> **Historical evidence:** This page records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only.

> English primary version: [API.md](API.md) · Deutsche Fassung: [API.de.md](API.de.md) · Version française: [API.fr.md](API.fr.md) · Versión en español: [API.es.md](API.es.md)

Architecture and failure handling: [ENGINEERING.md](ENGINEERING.md).

This page describes the part of the Zendure cloud interface that the integration uses. It is written for users who want to know what leaves their Home Assistant instance and for contributors who work on the client. It is not a specification of the Zendure service.

## 1. Scope

- The integration talks only to the Zendure cloud: HTTPS for account and device data, and the cloud MQTT broker for live values.
- The cloud interface is **not officially documented** by Zendure. It can change without notice, and a change can break the integration.
- The client follows the request shape of the Zendure Android app. The integration does not use the app itself.
- **The integration only calls read endpoints.** Other endpoints, including any that change settings, are not documented here.
- This project does not check whether the terms allow automated access.

## 2. Transport and base URL

- All HTTP requests use HTTPS and the HTTP method POST, with an empty body or a JSON body.
- Default base URL: `https://app.zendure.tech/v2/`. The path of each endpoint is appended to it.
- The sign-in answer can name a regional server (`serverNodeUrl`). The integration uses it only if it starts with `https://`. Otherwise the default base URL is kept.
- Timeout: 30 s per request (`REQUEST_TIMEOUT_S`).
- Responses are read as UTF-8 and must be a JSON object.

## 3. Request conventions

### Headers

Only header names are listed here. Values are set by the client.

| Header | Purpose |
|---|---|
| `Accept-Language` | Language of server messages. |
| `appVersion` | App version the request declares. Part of the signed data. |
| `timestamps` | Time of the request as Unix time in seconds. Part of the signed data. |
| `sign` | Signature of the request. It is derived from the app version, the path and the timestamp. The procedure is not documented here. |
| `style` | Fixed value sent with each request. Purpose not established. |
| `Blade-Auth` | Session token as a bearer token. Sent with every request except sign-in. |
| `Content-Type` | JSON, only when a body is sent. |

### Response envelope

Each answer is a JSON object with the fields `code`, `msg` and `data`.

| Condition | Client behaviour |
|---|---|
| HTTP 401, or `code` 401 | Session not accepted. The client raises an authentication error. |
| Other HTTP status 400 or above | Error with the HTTP status. |
| `code` 200 | Success. `data` is used. |
| Any other `code` | Error with the code. The server message is not logged. |
| Not JSON, or not a JSON object | Error without a code. |
| Timeout or network error | Error without a code. |

## 4. Endpoints used

Paths are relative to the base URL. The fields that are read are listed in this section and in sections 5 and 6.

| Path | Purpose | Request | Response fields used | Guest and shared accounts |
|---|---|---|---|---|
| `auth/app/token` | Sign-in with account and password. | Account, password, app type `Android`, grant type `password`, empty tenant. | `accessToken`, `serverNodeUrl`, `userId`, `iotUrl`, `iotUserName`, `iotPassword`. | Same request for every account type. No separate code path. |
| `productModule/device/queryDeviceListByConsumerId` | Devices of the account. | No body. | List items: `id`, `productType`, `standard`, `productKey`, `deviceKey`, and one of `name`, `deviceName`, `productName`. | Not observed separately. Results are merged with the shared path by device ID. |
| `hems/system/list` | Home systems, first page. | `pageNum` 1, `pageSize` 50. | `records` (or the list itself): `id` of each system. | Finds systems shared with the account. Maintainer test on a live instance: guest and main account see the same system. Not reproducible from the repository. |
| `hems/system/detail` | Devices and settings of one home system. | `id` (system ID). | `id`, `chargeLimit`, `dischargeLimit`, `currentLimit`, and `deviceList`: `deviceId`, `productType`, `standard`, `productKey`, `deviceKey`, and name fields. | As above: same device IDs in the maintainer test. |
| `device/solarFlow/detail` | Values of a SolarFlow device. | `deviceId`. | Fields in section 5. | Requested with the device ID for shared and own devices alike. Reported as working for shared devices in a maintainer test. No response recorded in the repository (unverified). |
| `device/ct/circuit/detail` | Values of a smart meter. | `deviceId`. | `totalPower`, `totalActiveEnergy`, `totalReverseEnergy`, `circuits` (section 5). | As above (unverified). |

The sign-in answer also gives `userId`. The integration uses it as the unique ID of the config entry.

The sign-in answer contains `accessToken` (the session token) and `iotPassword`. The password for the MQTT broker is returned encrypted. The integration processes it with the public RSA key bundled from the Zendure Android app protocol. The key is public protocol data, not an account credential; the decryption method is not documented here.

## 5. Field reference

Status values follow [entity-catalog.md](entity-catalog.md) and `client/mapping.py`. "Raw" means the value as sent by the cloud. Units of raw values are inferred from the scaling in the code unless stated otherwise.

### Smart meter (`device/ct/circuit/detail`, and the MQTT report)

| Field | Raw unit and scaling | Entity key | Status |
|---|---|---|---|
| `totalPower` | W | `meter_power_w` | derived |
| `totalActiveEnergy` | Divided by 1000, shown as kWh | `meter_energy_total_kwh` | derived |
| `totalReverseEnergy` | Divided by 1000, shown as kWh | `meter_export_total_kwh` | derived |
| `circuits[].circuitNo` with `circuits[].gridPower` | W, per circuit 1 to 3 | `meter_phase1_w` to `meter_phase3_w` | derived |
| `circuits[].gridEnergy` (sum of all circuits) | Divided by 1000, shown as kWh | `meter_energy_today_kwh` | derived. Observed reset at UTC midnight (01:00 CET / 02:00 CEST). |
| `circuits[].reverseEnergy` (sum of all circuits) | Divided by 1000, shown as kWh | `meter_export_today_kwh` | derived. Observed reset at UTC midnight (01:00 CET / 02:00 CEST). |

### SolarFlow (`device/solarFlow/detail`)

| Field | Raw unit and scaling | Entity key | Status |
|---|---|---|---|
| `electricLevel` | % | `sf_soc_percent` | derived |
| `minSoc` | Divided by 10, shown as % | `sf_soc_min_percent` | derived |
| `socSet` | Divided by 10, shown as % | `sf_soc_set_percent` | derived |
| `packDataList[].maxTemp` | Divided by 10, shown as °C. Highest value over all packs. | `sf_pack_temperature_c` | derived (unit plausible from the local offset formula, not app-confirmed) |
| `outputLimit` | W | `sf_output_limit_w` | derived |
| `inverseMaxPower` | W | `sf_inverse_max_power_w` | derived |
| `outputPower` | W | `sf_output_power_w` | hypothesis (restored from HTTPS on 2026-12-31; live value 0 while charging; diagnostic and disabled by default) |
| `chargePower` | W | `sf_charge_power_w` | hypothesis (restored from HTTPS on 2026-12-31; live value 0 while charging; diagnostic and disabled by default) |
| `pvNum` | Count | `sf_pv_num` | derived |
| `solarInputPower` | W | `sf_pv_power_w` | verified (one approximate app comparison on 2026-12-11 around 09:15: 266 W vs direct entity 270 W; recorder 09:15:10) |
| `pvPower1`, `pvPower3` | W | `sf_pv1_power_w`, `sf_pv3_power_w` | verified (one app reading, 2026-12-11) |
| `pvPower2`, `pvPower4` | W | `sf_pv2_power_w`, `sf_pv4_power_w` | derived (0 W matched, non-zero values not yet compared, 2026-12-11) |
| `outputPackPower` (flow A) | W. Charge power. | `sf_pack_output_power_w` | verified (one app comparison) |
| `packInputPower` (flow B) | W. Discharge power. | `sf_pack_input_power_w` | derived |
| Flow A minus flow B | W. Positive while charging. | `sf_battery_power_w` | hypothesis |
| `gridInputPower` | W. SolarFlow AC input, not grid export or total household grid draw. | `sf_grid_input_w` | derived (one charging observation on 2026-12-11 around 16:38:20: 1000 W vs measuring plug ~999.7 W; not compared with app) |
| `outputHomePower` | W. Output to the house, not total consumption or battery power alone. | `sf_home_power_w` | verified (one approximate app comparison on 2026-12-11 around 09:15: 202 W vs direct HA entity 203 W; not a grid-direction check) |
| `gridOffPower` | W | `sf_off_grid_w` | derived (device and daily-energy evidence; no power comparison) |
| `gridOffPower2` | W | not mapped | not present on this device |
| `acOutputPower` | W | `sf_ac_output_power_w` | hypothesis |
| `dcOutputPower` | W | `sf_dc_output_power_w` | hypothesis |
| `invOutputPower` | W | `sf_inverter_output_power_w` | hypothesis |
| `chargeAvailPower` | W | `sf_charge_available_w` | hypothesis |
| `dischargeAvailPower` | W | `sf_discharge_available_w` | hypothesis |
| `todayEnergy` | Wh | `sf_today_energy_kwh` | hypothesis |
| `remainOutTime` | Minutes assumed. 59940 means no estimate. | `sf_remaining_output_min` | hypothesis |
| `remainInputTime` | Minutes assumed. 59940 means no estimate. | `sf_remaining_input_min` | hypothesis |
| `packNum` | Number of battery packs reported by the cloud. | `sf_pack_num` | derived |
| `packState` | Code, meaning not established | `sf_pack_state` | hypothesis |
| `gridState` | Code, meaning not established | `sf_grid_state` | hypothesis |
| `faultLevel` | Code, meaning not established | `sf_fault_level` | hypothesis |
| `packDataList[0].totalVol` | Divided by 100, shown as V | `sf_pack_voltage_v` | derived |
| `packDataList[0].maxVol` | Divided by 100, shown as V per cell | `sf_cell_max_voltage_v` | derived |
| `packDataList[0].minVol` | Divided by 100, shown as V per cell | `sf_cell_min_voltage_v` | derived |
| `packDataList[0].version` | Text | `sf_battery_firmware` | derived |
| `packDataList[n].socLevel` | Percent | `sf_pack<n>_soc_percent` | derived |
| `packDataList[n].power` or `batcur × totalVol / 100` | W | `sf_pack<n>_power_w` | derived |
| `packDataList[n].batcur` | Signed 16-bit raw divided by 10, in A | `sf_pack<n>_current_a` | derived |
| `packDataList[n].state` | 0 standby, 1 charging, 2 discharging | `sf_pack<n>_state` | derived |
| `packDataList[n].heatState` | 0 off, 1 on | `sf_pack<n>_heat_state` | derived |

### HEMS system (`hems/system/detail`)

| Field | Raw unit and scaling | Entity key | Status |
|---|---|---|---|
| `id` | System identifier used to match the HEMS device | none (device identifier only; not an entity) | verified in the live detail response |
| `chargeLimit` | W | `hems_charge_limit_w` | verified (live 1200 W; matches the app reading from 2026-12-10) |
| `dischargeLimit` | W | `hems_discharge_limit_w` | verified (live 800 W; matches the app reading from 2026-12-10) |
| `currentLimit` | A | `hems_current_limit_a` | verified (live 63 A; matches the app reading from 2026-12-10) |

The HEMS list summary contains zero values; the integration reads these fields from `hems/system/detail`. Only these three settings are mapped as read-only diagnostic sensors on a separate HEMS device; no identifiers, tariff, location or write paths are exposed.

SolarFlow AC input is enabled by default for new installations; existing registry entries keep their setting. The measuring plug shows positive values in both directions; this one charging observation does not validate other operating modes.

PV total power is enabled by default for new installations; existing registry entries keep their setting. The separate calculated PV energy total integrates PV1–PV4, not `solarInputPower`; its daily comparison and non-zero comparisons of PV2 and PV4 remain open. The earlier 11 W snapshot with PV1–PV4 at 0 W remains unresolved.

Voltages are read from the first pack only. Every other numeric or boolean field of the SolarFlow answer is either in this table or listed with its reason in [entity-catalog.md](entity-catalog.md). A test enforces this for each new field.

Serial numbers, device keys and network addresses are never stored as entities.

## 6. MQTT broker

- **Connection.** Host from `iotUrl`, default port 1883 for plain TCP. Port 8883 is available as an opt-in TLS mode. When enabled, the client preflights the Zendure host allowlist and private RootCA/leaf/issuer chain, then Paho requires a certificate chain signed by the pinned RootCA. Because the live certificate has no public DNS SAN, public hostname matching is intentionally disabled after the separate preflight.
- **Login.** User name from `iotUserName`. Password from `iotPassword`, decrypted as described in section 4. The client ID is the session token. The token is therefore sent in clear text with the connection. Whether the broker logs it is unverified.
- **Keepalive and reconnect.** Keepalive 30 s. After a lost connection, paho waits between 1 s and 300 s before it tries again.
- **Direction.** The integration only subscribes. It never publishes.
- **Topics.** Built from the product key and the device key of each supported device in the device list:
  - Smart meter: `/<productKey>/<deviceKey>/properties/report`
  - SolarFlow: `/<productKey>/<deviceKey>/properties/energy`
- **Payload.** A JSON object. The integration reads:
  - `properties`: an object with the values. Smart meter: `totalPower`, `totalActiveEnergy`. SolarFlow: power, SOC, limits, remaining time and PV/grid/home/off-grid values when present.
  - `packData`: a list of battery pack objects. The first pack supplies temperature, total voltage, maximum/minimum cell voltage and firmware in supported mappings.
  - `circuits`: a list of objects with `phase` and `p` (smart meter report only). Other entries are ignored.
  - Other keys in a message are ignored unless a supported mapping is present.
- **Failure.** A message that is not JSON or not a JSON object is ignored.

## 7. Sessions

- The client signs in once per session and reuses the session token for all requests.
- A new sign-in happens only when the session is rejected (HTTP or code 401). The coordinator retries the poll once after a new sign-in. If that is rejected too, the stored password is treated as invalid and the reauthentication flow starts.
- **Observed:** in tests, signing in with the integration signed the Zendure app out on the phone. This suggests one active session per account. Not verified independently. The cloud does not document it.
- The session token is kept in memory. The account password is stored in the config entry; the app public key is bundled in the integration source. Version 1 entries drop a duplicate copy when it matches the bundled key; different legacy overrides are preserved for compatibility. [SECURITY.md](../SECURITY.md) describes the security model.

## 8. Shared access

- Own devices come from the consumer device list.
- Shared devices come from the home systems: the system list (first page) and, for each system, the device list of its detail. Shared devices are merged with own devices by device ID. The first occurrence wins, and own devices come first.
- **Maintainer test (not reproducible from the repository):** the guest account and the main account see the same home system and the same device IDs.
- **Failure of the shared path:** an authentication error on the shared path is treated as a failure of that path. It does not trigger a sign-in. Details are in [ENGINEERING.md](ENGINEERING.md), section 4.
- **Duplicate protection:** the config flow refuses a second entry for devices that another entry already uses. The check runs in the user step only.
- **HEMS-off discovery fallback (re-verified live 2027-01-01 on v2.1.0):** when **Add to HEMS** is disabled in the Zendure app, Zendure discovery may omit a previously known SolarFlow from the account or home-system lists. The coordinator merges the live list with supported devices recovered from the Home Assistant device registry and polls `device/solarFlow/detail` directly by device ID. This is read-only, uses no local protocol and no write endpoint, and keeps existing entities only while direct detail access succeeds (the general hold limit is 120 s). In the 2027-01-01 readback, all 55 entities stayed available for more than 14 hours; SolarFlow and meter values updated, and `hems/system/detail` continued to supply the three HEMS limit values. The per-device HEMS switch state itself is user-reported from the app; the readback observes the Home Assistant result. See [HEMS_OFF_LIVE_VERIFICATION.md](HEMS_OFF_LIVE_VERIFICATION.md).

## 9. Limits and behaviour

| Item | Value |
|---|---|
| Cloud poll interval | 60 s by default, adjustable from 10 s to 300 s (`DEFAULT_POLL_INTERVAL_S`, `MIN_POLL_INTERVAL_S`, `MAX_POLL_INTERVAL_S`) |
| Requests per poll | Normally 2 + S + D. S is the number of home systems on the first page, D the number of supported devices. During the shared-path pause: 1 + D. |
| Timeout per request | 30 s |
| Total time for setup validation | 65 s |
| Pause of the shared path after a failure | 600 s |
| Cache of shared devices after a failure | At most 3600 s |
| Keeping values of a failed device | At most 120 s |
| Age limit of live MQTT values | 120 s |
| MQTT reconnect delay | Between 1 s and 300 s |

The poll has no backoff of its own. After a failed poll the next poll follows the regular interval. The request counts are derived from the code and not measured.

## 10. Not documented on purpose

- **Other endpoints.** The integration only calls read endpoints. Endpoints for changing device settings or for other actions are not documented.
- **Cryptographic details.** The signature construction and broker-password decryption algorithm are not documented. The bundled public key is described above; private or account-specific keys are not included.
- **Device control.** Controlling devices is not part of this integration and is not described. The D0 is a read-only measuring source. SolarFlow write candidates and the HEMS arbitration decision are documented in [CONTROL_SCOPE.md](CONTROL_SCOPE.md).
- **Write path check (static, 2027-01-01, v2.1.0).** `client/api.py` defines six endpoint constants: sign-in and five read endpoints. The HTTP method `POST` is the transport for signed requests, not a write operation. The integration registers no services, exposes only sensor entities and has no device command, MQTT publish or write method. Possible future write candidates are reviewed in [CONTROL_SCOPE.md](CONTROL_SCOPE.md).

## Related documents

- [ENGINEERING.md](ENGINEERING.md): architecture, timing, failure modes, quality gates.
- [entity-catalog.md](entity-catalog.md): status and reason for each field, and the open points.
- [FINDINGS.md](FINDINGS.md): evidence and measurement log for the data.
