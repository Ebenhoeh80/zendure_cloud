# Zendure Cloud (read-only) for Home Assistant

> Deutsche Fassung: [README.de.md](README.de.md)

Status: **beta (0.1.0b1)**. Read-only. Not affiliated with Zendure.

Domain: `zendure_cloud`.

## What it does

Signs in with the account's username and password (the same way the Zendure app does), finds the devices on the account, and creates Home Assistant entities for:

- **Smart Meter D0:** total power, power per phase (1 to 3), total energy, total export, energy today, export today.
- **SolarFlow 800 Pro:** battery state of charge, minimum and target state of charge, battery temperature, output limit, maximum inverter power.
- Devices shared with your account (guest or family access) are found as well. Both accounts show the same system.
- **Unverified power flows** (PV, battery, grid, home usage, off-grid outlet): created, but disabled by default.

Which cloud field becomes which entity, and why some fields do not, is described in [docs/entity-catalog.md](docs/entity-catalog.md).

Each sensor has the attribute `evidence_status`:

| Value | Meaning |
|---|---|
| `verified` | Compared with the value shown in the Zendure app. |
| `derived` | Follows from the payload structure or a consistent measurement. Not compared with the app. |
| `hypothesis` | Plausible from field names or labels. Not validated. Do not use for automations. |

## Installation

### HACS (custom repository)

1. In HACS, open the menu, choose **Custom repositories**, and add this repository as category **Integration**.
2. Install **Zendure Cloud (read-only)** and restart Home Assistant.

### Manual

1. Copy `custom_components/zendure_cloud/` into the `custom_components` folder of your Home Assistant configuration.
2. Restart Home Assistant.

### Setup

1. Settings, Devices and services, **Add integration**, search for "Zendure Cloud (read-only)".
2. Enter the account, the password and the app public key (see below).

## App public key

The cloud requires a signed request header. The signature uses a public key that is part of the Zendure app. The key is not included in this repository and this project does not provide it. You need the public key of the Zendure app. Enter it in the setup form as Base64 text (SPKI format). Home Assistant stores it with the account and password.

## Important behaviour

- **One session per account.** Zendure allows only one active app session. Signing in here logs out the Zendure app on your smartphone. Sign in there again afterwards.
- **Polling.** Every 60 seconds, using one session. A new sign-in happens only when the cloud rejects the session.
- **Reauthentication.** If the password changes, Home Assistant asks for it again.
- **No writes.** The integration sends only read requests. It cannot change settings or control devices.

## Changing the login or the app key

Settings, Devices and services, Zendure Cloud, the three dots, **Reconfigure**. The new values are checked before they are saved.

## Troubleshooting

| What you see | What to do |
|---|---|
| "The same devices are already set up through another entry" | Use that entry, or remove it first. |
| A repair appears: "Sign-in needed" | Open the repair and sign in again. The repair disappears after a successful sign-in. |
| "The Zendure cloud did not answer in time" | Check that your Home Assistant host has internet access and can resolve `app.zendure.tech`. Then try again. |
| "Sign-in was rejected" | Check the account and password, the same ones you use in the Zendure app. |
| "The app public key could not be read" | Copy the whole key again. It is one long Base64 text. |
| "No SolarFlow or smart meter devices were found" | Check that the devices are added to the account in the Zendure app. |
| Entities show "unavailable" | Download the diagnostics (entry menu, Download diagnostics). It shows the last values and the status of each one, without credentials. |

## Tests

```
pip install -r requirements-test.txt
python -m pytest
```

Library tests run without Home Assistant. The integration tests use the Home Assistant test harness, which needs Linux (it uses `fcntl`).

## Limits and risks

- The endpoints are not documented by Zendure. They can change without notice, and then the integration stops working.
- The request signature is taken from the app. A change on the server side breaks the integration.
- Zendure's website terms forbid automated access. Whether they apply to the app API is not clear. Use at your own risk.
- Values are not calibrated. Do not use them for billing.
- The password is stored in plain text in the Home Assistant configuration storage.

## Licence

Apache License 2.0. See [LICENSE](LICENSE).

## Disclaimer and trademarks

- This project is an independent, unofficial integration. It is not affiliated with, endorsed by or supported by Zendure.
- "Zendure" and product names are trademarks of their owners. They are used only to describe compatibility.
- The software is provided "as is", without warranty. Use at your own risk. The Apache License 2.0 excludes warranty and liability to the extent the law allows. Liability for intent, gross negligence and personal injury cannot be excluded in every jurisdiction.
