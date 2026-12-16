# Zendure Cloud (read-only)

> English primary version: **English** · Deutsche Fassung: [Deutsch](info.de.md) · Version française: [Français](info.fr.md) · Versión en español: [Español](info.es.md)

Read-only Home Assistant integration for Zendure devices on your Zendure account. It uses the same
cloud service as the Zendure app. Status: 1.0.0 stable read-only release; the cloud interface is not officially documented. Not affiliated with Zendure.

## What it does

- **Smart Meter D0:** total power, power per phase, total energy and export, energy today.
- **SolarFlow 800 Pro2:** battery state of charge and limits, battery temperature, output limit,
  maximum inverter power.
- **Own and shared devices:** devices shared with your account (guest or family access through the
  home system) are found as well. A guest account works when the system is shared with it.
- **Live values:** the MQTT broker of the Zendure cloud delivers live values for the smart meter and
  the SolarFlow, between the polls (60 seconds by default). The integration only reads them.
- Unverified values (hypotheses) are created, but disabled by default. Each sensor has an
  `evidence_status` attribute (`verified`, `derived` or `hypothesis`).

## Setup

1. Settings, Devices and services, **Add integration**, search for "Zendure Cloud (read-only)".
2. Enter the account, the password and the Zendure app public key. The key is not included in
   this project; you need to obtain it yourself.
3. Optional: change the poll interval under Settings > Devices & services > Zendure Cloud (read-only) > Configure. Default 60 seconds, range 10 to 300 seconds. Shorter intervals send more requests to the cloud.

## Limits

- Read-only: the integration cannot change settings or control devices.
- One active session per account: in our tests, signing in here logged the Zendure app out.
- Zendure does not document this cloud API. It can change without notice and then the integration
  stops working.
- Values are not calibrated. Do not use them for billing.
- Security: the account password and the app public key are stored in plain text in the Home
  Assistant configuration entry.
- Security: the live MQTT connection is plain TCP on port 1883, without TLS. The broker password and
  the session token travel unencrypted. The session token is used as the MQTT client ID.

Full documentation, troubleshooting and risks: [README](https://github.com/Ebenhoeh80/zendure_cloud/blob/main/README.md).
