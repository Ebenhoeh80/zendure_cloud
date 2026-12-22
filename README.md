[Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md)

# Zendure Cloud (read-only) — Home Assistant

[![HACS](https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge)](https://github.com/hacs/default)
[![GitHub Release](https://img.shields.io/github/v/release/Ebenhoeh80/zendure_cloud?style=for-the-badge&color=blue)](https://github.com/Ebenhoeh80/zendure_cloud/releases)
[![Tests](https://github.com/Ebenhoeh80/zendure_cloud/actions/workflows/tests.yml/badge.svg)](https://github.com/Ebenhoeh80/zendure_cloud/actions/workflows/tests.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-green.svg?style=for-the-badge)](LICENSE)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2026.10+-41BDF5.svg?logo=home-assistant&logoColor=white)](https://www.home-assistant.io)

A read-only Home Assistant integration that brings Zendure **cloud measurements** into dashboards, history and automations.
It reads the Zendure cloud through polling and MQTT live updates — it does not use a local device protocol and cannot control devices.

**Release status:** `1.0.3` is the candidate stable read-only release. Current status and the difference to this local checkout are documented in the [1.0.2 release status](docs/RELEASE_STATUS_1_0_2.md); the dated 1.0.1 evidence remains in the [1.0 release readiness assessment](docs/1.0_RELEASE_READINESS.md).

**Stable read-only.** The cloud interface is not officially documented. Release 1.0.2 is declared in [`manifest.json`](custom_components/zendure_cloud/manifest.json); the domain is `zendure_cloud`. License: Apache License 2.0. Not affiliated with Zendure.

---

## Quick start

1. Open Zendure Cloud in HACS from the [direct HACS link](https://my.home-assistant.io/redirect/hacs_repository/?owner=Ebenhoeh80&repository=zendure_cloud&category=integration), or search for **Zendure Cloud (read-only)** in the HACS marketplace. Until the default-catalog review is complete, add `Ebenhoeh80/zendure_cloud` as a custom repository of category **Integration**.
2. Install **Zendure Cloud (read-only)** and restart Home Assistant.
3. Open **Settings > Devices & services**, choose **Add integration**, and search for `Zendure Cloud (read-only)`.
4. Enter your Zendure account and password. The integration is read-only: it does not send device commands or publish MQTT messages.

> **Before setup:** the account password is stored locally in the Home Assistant config entry, the cloud connection is used for polling, and this stable read-only integration also uses a Zendure MQTT broker connection. No value is suitable for billing until it has been calibrated and independently checked.

## Features

- **Read-only cloud integration** — no settings changes and no device commands.
- **Cloud polling plus MQTT live values** — cloud polling every 60 seconds by default, with MQTT updates between polls where the broker is available.
- **Per-battery-pack readings** — SOC, power, current, state and heating state for each reported pack (packs 1–8); no pack serial numbers are exposed.
- **Own and shared devices** — supports owner accounts and systems shared through guest or family access.
- **HEMS status** — a per-SolarFlow binary sensor reports a fresh `properties/energy` MQTT heartbeat within 60 seconds.
- **Evidence labels** — `verified`, `derived`, and `hypothesis` distinguish app comparisons, derived values, and unconfirmed fields.
- **Hypotheses disabled by default** — unconfirmed fields are created but disabled unless explicitly enabled.
- **Diagnostics and reconfiguration** — sign-in repair, options-based polling, credential reconfiguration and redacted diagnostics.

## Supported devices

| Device | Product type | Status |
|---|---:|---|
| Smart Meter D0 | 25 | Supported |
| SolarFlow 800 Pro2 | 22 | Supported |
| Other Zendure devices | — | Not supported |

See [docs/entity-catalog.md](docs/entity-catalog.md) for field-to-entity mappings and evidence status.

## Supported functions

- Read power, energy, battery and PV entities.
- Follow live Smart Meter values and MQTT-provided SolarFlow values.
- Use entities in dashboards, history, the Energy dashboard and read-only automations.
- Configure the polling interval and reconfigure the account credentials.

No local protocol, cloud write operation, MQTT publish operation or device control is supported.

## Data updates / polling

- **Polling:** every 60 seconds by default; configurable from 10 to 300 seconds.
- **MQTT:** live values are used for 120 seconds after arrival, then polling or unavailable state resumes as applicable.
- Shorter polling intervals increase cloud request load.

## Use cases

- Monitor SolarFlow battery state and battery/PV power.
- Track Smart Meter power and energy over time.
- Alert on low battery state or sudden changes.
- Feed compatible, read-only measurements into Home Assistant dashboards and the Energy dashboard.

## Known notes and limits

- The Zendure interfaces are undocumented and may change.
- Values are not calibrated and must not be used for billing.
- No local access to devices is used.
- The app session and account sharing behavior can affect sign-in; see **Accounts and the Zendure app** below.
- When **Add to HEMS** is disabled in the Zendure app, account/device discovery lists may temporarily omit the SolarFlow. Existing HA device-registry entries are kept and the read-only detail endpoint is polled directly so the entities remain available while direct detail access continues to work.
- MQTT in the current implementation uses the broker connection described in **Security and privacy** below.

---

## Requirements

- A Zendure account: the main account that owns the system, or a guest account to which the system is shared.
- The public RSA key used by Zendure's Android app protocol is bundled in this integration. It is visible in the source code and release ZIP and is not an account credential. The key was taken from app protocol version 7.2.0; other platform or region variants have not been independently checked. A server-side rotation or protocol change requires an integration update.
- Home Assistant 2026.10.0 or newer, as declared in [`hacs.json`](hacs.json).

## Installation

### HACS (Marketplace)

[Open Zendure Cloud in HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=Ebenhoeh80&repository=zendure_cloud&category=integration), then install **Zendure Cloud (read-only)** and restart Home Assistant.

Until the repository is listed in the default HACS/Marketplace catalog:

1. In HACS, open the menu, choose **Custom repositories**, and add `Ebenhoeh80/zendure_cloud` as category **Integration**.
2. Install **Zendure Cloud (read-only)** and restart Home Assistant.

### Manual

1. Copy `custom_components/zendure_cloud/` into the `custom_components` folder of your Home Assistant configuration.
2. Restart Home Assistant.

## Setup

1. Go to **Settings, Devices and services**, select **Add integration**, and search for "Zendure Cloud (read-only)".
2. Enter the account and password; no app-key field is shown.
3. Before the entry is saved, the integration checks the sign-in using the bundled app key and checks the device list.

**Guest account.** The system must be shared with the guest account. The guest account then sees the same devices as the main account.

**One entry per device set.** A second entry for the same devices is refused with a message. Use the existing entry, or remove it first.

**Changing the login.** Settings, Devices and services, Zendure Cloud, the three dots, **Reconfigure**. The same bundled public key is used; only the account credentials can be changed.

**Signing in again.** If the cloud rejects the stored password, Home Assistant creates the repair "Zendure sign-in required" and asks for the password again. Open the repair and sign in again. The repair disappears after a successful sign-in.

## Polling interval

The integration polls the Zendure cloud at a fixed interval. To change it, open **Settings > Devices & services > Zendure Cloud (read-only) > Configure** and set the field **Poll interval**.

- **Default:** 60 seconds. **Range:** 10 to 300 seconds.
- **Load on the cloud.** A shorter interval sends more requests to the Zendure cloud. Use the default unless you need faster updates.

## Accounts and the Zendure app

Please read this before you set up the integration. It explains what happens to the Zendure app on your phone.

### What we observed

- **One sign-in at a time.** In our tests, signing in to a Zendure account with the integration **logged out the Zendure app** on the phone that used the same account. You then have to sign in to the app again.
- **Why this matters.** The integration signs in once when it starts and again only when the cloud stops accepting the session, for example after a password change. Every other update uses the same session. The app logout therefore happens at setup and at each new sign-in, not every minute.
- **Not checked by this project:** whether Zendure allows only one session per account in every case. We only report what we observed.

### Option 1: use your main account

This is the simplest setup. Enter the main account in the integration.

- The integration sees your system and all its devices.
- Each time the integration signs in, the Zendure app on your phone is logged out. Sign in to the app again afterwards.

Use this option if you do not mind signing in to the app again now and then.

### Option 2: a second account with shared access (recommended idea)

The idea: the integration uses a **second Zendure account**, and your main account shares the system with it. You keep using the app with your main account, and the integration uses the second account.

Steps (the exact menu names depend on the app version, so search the app for "share" or "family"):

1. **Create a second account.** Use a second e-mail address. An alias of your own address (for example `you+zendure@example.com`) usually works, if your mail provider supports it.
2. **Share the system.** In the Zendure app, signed in with your **main** account, open the system and share it with the second account. The app may call this family access or guest access.
3. **Check the share.** Sign in to the Zendure app with the second account once and check that it shows the same devices. You can then sign out of the app with the second account again.
4. **Add the integration with the second account.** Enter only the second account and its password; the bundled app key is used automatically.

What this gives you:

- Your main account stays signed in on your phone. The integration does not sign in to the main account.
- The second account is only used by Home Assistant. If the integration signs in to it, only the second account's app session is affected.
- The integration only reads data. It never changes your system.

Things to know before you rely on this:

- **Not yet verified on a phone:** whether your main app stays signed in while the integration uses the second account. Test it once after the setup, and tell us the result in an issue if it differs.
- **Access is granted to the second account.** Anyone who has the second account's password can see the shared system. Use a strong, unique password for it.
- **You can revoke the share at any time** in the Zendure app. The integration then loses access to the devices.
- **Sharing is set up by the owner.** The second account cannot share the system with itself.

If sharing is not possible for your system or app version, use Option 1.

### Summary

| Setup | Phone app | What you do |
| :--- | :--- | :--- |
| Main account | Logged out when the integration signs in | Sign in to the app again after setup and after a new sign-in |
| Second account with shared access | Main account stays signed in (to be tested) | Set up the share once, then use the integration with the second account |

## Entities

Entity names come from the integration's translations. The full list is in [docs/entity-catalog.md](docs/entity-catalog.md).

| Group | Examples | Status | Enabled by default |
|---|---|---|---|
| Smart Meter D0 | Total power, power per phase (1 to 3), total energy, total export, energy today, export today | `derived` | yes |
| SolarFlow battery | State of charge, minimum and target state of charge, battery voltage, cell voltages, charge and discharge power, charge and discharge energy totals (calculated), firmware | `verified`, `derived` | yes |
| SolarFlow output and limits | AC input power, output limit, maximum inverter power, number of PV inputs | `derived` | yes |
| SolarFlow, verified or derived | Output to home (`verified`), off-grid outlet (`derived`, power comparison open), PV total power, PV inputs 1 and 3 (`verified`), PV inputs 2 and 4 (`derived`, 0 W only) | `verified`, `derived` | yes |
| SolarFlow PV energy total | PV energy total (calculated): sum of the four PV inputs | `derived` | yes |
| SolarFlow, unverified | Battery power (sum), AC and DC output, remaining output time, energy of the day (Wh), state codes | `hypothesis` | no |
| SolarFlow HEMS status | Binary sensor `sf_hems_active` for each SolarFlow; on means a fresh `properties/energy` MQTT heartbeat arrived within 60 seconds | `derived` | yes |
| Live values over MQTT | Smart meter values update the existing entities. SolarFlow output power and charge power are two new entities. | `derived` (meter); `hypothesis` (SolarFlow) | yes (meter); no (SolarFlow) |

PV total power (`solarInputPower`, `sf_pv_power_w`) is verified against one approximate comparison on 2026-12-11 around 09:15: the app showed 266 W and the direct Home Assistant entity 270 W (recorder at 09:15:10). It is enabled by default for new installations; existing registry entries keep their setting. This does not verify the calculated PV energy total or resolve the earlier 11 W discrepancy with the channels.

Output to home (`outputHomePower`, `sf_home_power_w`) is verified against one approximate comparison on 2026-12-11 around 09:15: app 202 W, direct Home Assistant entity 203 W. It is not total consumption or battery power alone, and does not establish grid import/export direction.

SolarFlow AC input (`gridInputPower`, `sf_grid_input_w`) is `derived` from one natural charging phase on 2026-12-11 around 16:38:20: 1000 W versus ~999.7 W at a measuring plug. No app comparison or validation of other modes; the plug displays positive values in both directions. It is not grid export or total household grid draw. Enabled by default for new installations; existing registry entries keep their setting.

The two SolarFlow MQTT entities appear after the first live message. See [Data sources and freshness](#data-sources-and-freshness).

## Energy dashboard

The integration provides two calculated battery totals for the Energy dashboard of Home Assistant:

- **Battery charged total (calculated):** energy that went into the battery.
- **Battery discharged total (calculated):** energy that came out of the battery.

Add them in the battery section of the Energy dashboard: the charged total as energy going into the battery, the discharged total as energy coming out of it.

- The values are **calculated** from the battery power. They are estimates, not counter readings. Compare them with the Zendure app before you rely on them.
- The PV energy total (calculated) is the sum of the four PV inputs, integrated the same way. It is `derived` and enabled by default for new installations. It can be chosen as the solar source in the Energy dashboard: select it by its display name, not by its entity ID. For existing installations the entity keeps its current enabled state. The value is an estimate; it is not yet compared with the daily totals of the app.
- **Existing installations:** helper sensors that you created for the battery totals are no longer needed. Check the new sensors against the app first, then remove the helpers if you do not use them any more.
- **Smart Meter D0 grid sources:** use `meter_energy_today_kwh` for grid import and `meter_export_today_kwh` for export in period-based Energy-dashboard views. Select them by their translated display names; existing installations may use a different entity namespace.

| Sensor | Meaning | Use in the Energy dashboard |
|---|---|---|
| `meter_energy_today_kwh` | Energy imported today from the grid | Suitable for the today's grid-import view |
| `meter_export_today_kwh` | Energy exported today to the grid | Suitable for the today's export view |
| `meter_energy_total_kwh` | Lifetime cumulative grid-import counter | Diagnostics and long-term history; not a period value |
| `meter_export_total_kwh` | Lifetime cumulative export counter | Diagnostics and long-term history; not a period value |

A value such as `19859 kWh` is a lifetime counter value, equivalent to `19.859 MWh` since the counter basis. It is not a daily or yearly consumption value. Do not use lifetime counters as the grid-import source if you expect the dashboard to show periods and historical differences. Both daily sensors use `TOTAL` with a UTC-midnight `last_reset` (01:00 CET / 02:00 CEST), so the 1-hour reset is reported as a reset rather than negative energy. Export today is not yet confirmed against the Zendure app; existing negative long-term statistics are not retroactively rewritten.

## Evidence status

Public claims use the following vocabulary:

- **verified** — repeatedly or independently checked behavior;
- **measured** — a live measurement with date, source or test environment;
- **derived** — calculated or inferred from observed values;
- **hypothesis** — plausible but unconfirmed;
- **unknown** — no evidence; it is not implementation or support assurance.

Live, unit-test, mock and hardware evidence are separate. Examples and open comparisons are retained in the [entity catalog](docs/entity-catalog.md) and [findings](docs/FINDINGS.md). An app comparison does not turn a whole product line or every operating mode into a verified result.

## Data sources and freshness

- **Cloud polling.** At the polling interval (60 seconds by default, see Polling interval), using one session per account. A new sign-in happens only when the cloud rejects the session.
- **Live values over MQTT.** After sign-in, the integration connects to the MQTT broker of the cloud, if the sign-in answer contains the broker data. It subscribes to the messages of the smart meter and the SolarFlow. It only subscribes and never publishes.
- Live values update the entities between two polls. A live value older than 120 seconds is no longer used. Entities that also come from polling then show the polled value again. The two SolarFlow MQTT entities have no polled value and show "unavailable" instead. If the cloud detail request of one device fails, its last values stay for at most 120 seconds, then its entities show "unavailable".

- Without broker data in the sign-in answer, or when the broker refuses the connection, only polling runs. The MQTT connection reconnects automatically, with waits of up to 5 minutes.
- Setup is limited to 65 seconds in total. Each request to the cloud is limited to 30 seconds.

## Security and privacy

- **Stored in plain text.** The account password is stored in plain text in the Home Assistant config entry. Storage is local, but not encrypted. Anyone with access to your Home Assistant configuration or a backup can read it. The public app key is bundled in the source and is not an account credential; version 1 entries drop a duplicate copy when it matches the bundled key, while different legacy overrides are preserved for compatibility.
- **MQTT transport is configurable.** Plain TCP on port 1883 remains the compatibility default. An opt-in TLS mode on port 8883 validates the Zendure MQTT host allowlist, the pinned EMQ RootCA, leaf/issuer validity and RSA signatures. The live broker uses a private RootCA and does not expose a public DNS SAN, so public hostname matching is intentionally disabled after the separate host-and-chain preflight; the Paho connection still requires a certificate chain signed by the pinned RootCA. Broker credentials and the session token are not sent in logs or diagnostics.
- **Logs.** The integration does not write the password or tokens to the Home Assistant log.
- **Diagnostics.** The diagnostics download redacts the account, the password, the app key, and the entry's identifier and title. Devices appear only as `device_1`, `device_2` and so on, without device IDs or names.
- **No commands, nothing published.** The integration sends only read requests to the cloud. It does not publish anything to the MQTT broker.

## Limits and risks

- **Undocumented interfaces.** Zendure does not document the cloud interfaces. They can change without notice. Then the integration stops working.
- **Request signature from the app.** The request signature comes from the Zendure app. A change on the server side breaks the integration.
- **One session per account.** In our tests, signing in here logged the Zendure app out on your smartphone. Sign in there again afterwards.
- **Terms of use.** The project does not check whether the terms of use of Zendure allow automated access. You decide for yourself whether to use the integration.
- **No local access.** The integration only talks to the Zendure cloud. It does not reach the devices in your network.
- **Not calibrated.** Values are not calibrated. Do not use them for billing.
- **Unconfirmed:**
  - the direction of the battery flows. The charge flow matched the app once (11 W while charging). Charging from PV surplus has not been checked; a natural AC charging phase was observed, without an app comparison. The discharge flow is derived from external sources and one measured event, and has not been compared with the app,
  - the battery power (sum, positive = charging) and the live output and charge values, which are still hypotheses,
  - the energy of the day in Wh: the app's daily balance was not reproduced,
  - the assignment of the PV channels,
  - the daily reset of the meter's daily counters,
  - the units of individual fields,
  - the meaning of the state codes (`packState`, `gridState`, `faultLevel`).

## Examples

A notification when the battery stays below 20 % for five minutes. The automation only sends a message. It does not act on any device.

```yaml
alias: SolarFlow battery low
description: Notify when the battery state of charge stays below 20 % for more than five minutes. The automation sends a message only.
triggers:
  - trigger: numeric_state
    entity_id: sensor.solarflow_800_pro2_akku_ladestand
    below: 20
    for: "00:05:00"
actions:
  - action: notify.mobile_app_your_phone  # replace with your notify service
    data:
      message: "SolarFlow battery is below 20 %."
```

The entity ID depends on your device name and on the language of Home Assistant. Check it under Settings > Devices & services > Entities before you use this example.

## Removal

1. Go to **Settings > Devices & services**, open **Zendure Cloud (read-only)**, open the three-dot menu, and select **Delete**.
2. Optional: in HACS, open the integration, use the three-dot menu, and remove it. If you installed the integration manually, delete the folder `custom_components/zendure_cloud/` from your Home Assistant configuration.
3. Restart Home Assistant.

- Deleting the entry removes the integration's access to the Zendure cloud. The Zendure app and your system are not changed, because the integration only reads data.
- After deletion, the entities of this integration no longer appear in the entity registry.

## Troubleshooting

| What you see | What to do |
|---|---|
| "These devices are already set up through another entry." | Use that entry, or remove it first. |
| Repair "Zendure sign-in required" | Open the repair and sign in again. The repair disappears after a successful sign-in. |
| "The Zendure cloud did not answer in time." | Check that your Home Assistant host has internet access and can resolve `app.zendure.tech`. Then try again. |
| "Sign-in was rejected. Check the account and the password." | Use the same account and password as in the Zendure app. |
| "The bundled Zendure app public key is invalid." | Update the integration. If the error persists, report it with redacted diagnostics. |
| "No devices were found for this account." | Check that the devices are assigned to the account in the Zendure app. A guest account needs the system shared with it. |
| "This login belongs to a different Zendure account than the one set up." | Use the original account, or remove this entry and set up the other account. |
| Entities show "unavailable" | Download the diagnostics (entry menu, Download diagnostics). It shows the last values and the status of each one, without credentials. |

## Documentation

Start with the [documentation index](docs/README.md), then use:

- [Engineering notes](docs/ENGINEERING.md): architecture, failure modes and quality checks.
- [API notes](docs/API.md): the cloud interfaces the integration reads, read-only.
- [Findings](docs/FINDINGS.md): which cloud fields are verified, derived or open, with the evidence for each.
- [Entity catalog](docs/entity-catalog.md): which cloud field becomes which entity, and why others do not.
- [Releasing](RELEASING.md): release steps.
- [Next steps](docs/NEXT_STEPS.md): prioritized work and public-write approvals.
- [Gold-standard implementation plan](GOLD_STANDARD_PLAN.md): evidence-driven local plan and execution gates.
- [Read/control scope](docs/CONTROL_SCOPE.md): D0 read-only scope and HEMS-aware SolarFlow write review.
- [Roadmap](docs/roadmap.md): planned work.

## Development

```
pip install -r requirements-test.txt
python -m pytest
python -m ruff check custom_components tests tests_ha
python -m ruff format --check custom_components tests tests_ha
```

### WSL test environment

Use WSL when running from Windows:

```
wsl -e bash /mnt/c/Users/ebenh/OneDrive/Coding/zendure_cloud/tools/wsl_setup.sh
wsl -e bash /mnt/c/Users/ebenh/OneDrive/Coding/zendure_cloud/tools/wsl_test.sh
```

The setup script creates a separate virtual environment in `~/.venv-zendure`; it does not change the Windows Python environment or add device credentials.

- The tests in `tests/` run without Home Assistant.
- The tests in `tests_ha/` use the Home Assistant test harness, which needs Linux (it uses `fcntl`).
- Changes are listed in [CHANGELOG.md](CHANGELOG.md). The release steps are in [RELEASING.md](RELEASING.md). Planned work is in [docs/roadmap.md](docs/roadmap.md).

## Contributing, security and support

- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md)
- Security issues: please report them confidentially, see [SECURITY.md](SECURITY.md)
- Support: [SUPPORT.md](SUPPORT.md)
- Code of conduct: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

## Licence

Apache License 2.0. See [LICENSE](LICENSE).

## Disclaimer and trademarks

- This project is an independent, unofficial integration. It is not affiliated with, endorsed by or supported by Zendure.
- "Zendure" and product names are trademarks of their owners. They are used only to describe compatibility.
- The software is provided "as is", without warranty. Use at your own risk. The Apache License 2.0 excludes warranty and liability to the extent the law allows. Liability for intent, gross negligence and personal injury cannot be excluded in every jurisdiction.
