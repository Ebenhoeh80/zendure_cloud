# Zendure Cloud (read-only)

> English primary version: **English** · Deutsche Fassung: [Deutsch](info.de.md) · Version française: [Français](info.fr.md) · Versión en español: [Español](info.es.md)

Read-only Home Assistant integration for Zendure devices on your Zendure account. It uses the same
cloud service as the Zendure app. Status: 2.1.0 stable read-only release; the cloud interface is not officially documented. Not affiliated with Zendure.

## What it does

- **Smart Meter D0:** total power, power per phase, total energy and export, energy today.
- **SolarFlow 800 Pro2:** battery state of charge and limits, battery temperature, output limit,
  maximum inverter power.
- **HEMS system:** read-only maximum charge limit, maximum discharge limit and maximum current.
- **Own and shared devices:** devices shared with your account (guest or family access through the
  home system) are found as well. A guest account works when the system is shared with it.
- **HTTPS polling only:** values are read from the Zendure cloud by HTTPS polling (60 seconds by
  default). The integration does not connect to an MQTT broker.
- Unverified values (hypotheses) are created, but disabled by default. Each sensor has an
  `evidence_status` attribute (`verified`, `derived` or `hypothesis`).

## Setup

1. Settings, Devices and services, **Add integration**, search for "Zendure Cloud (read-only)".
2. Enter the account and password. The public Zendure app key is bundled in this project and is not an account credential.
3. Optional: change the poll interval under Settings > Devices & services > Zendure Cloud (read-only) > Configure. Default 60 seconds, range 10 to 300 seconds. Shorter intervals send more requests to the cloud.

## Limits

- Read-only: the integration cannot change settings or control devices.
- One active session per account: in our tests, signing in here logged the Zendure app out.
- Zendure does not document this cloud API. It can change without notice and then the integration
  stops working.
- Values are not calibrated. Do not use them for billing.
- Security: the account password and the app public key are stored in plain text in the Home
  Assistant configuration entry.
- Security: the integration uses HTTPS cloud polling only and does not connect to an MQTT broker.

Full documentation, troubleshooting and risks: [README](https://github.com/Ebenhoeh80/zendure_cloud/blob/main/README.md).
