# Roadmap

> Deutsche Fassung: [roadmap.de.md](roadmap.de.md)

Goal: the most reliable read-only Zendure cloud integration for Home Assistant. Every item states what is done and how it was checked.

## Done in 0.4.0-beta.1

- **Own and shared devices.** Devices that an account can see through its home system (guest or family access) are found and merged with the own devices by device id. Checked live: the guest account and the main account receive the same system and the same device ids.
- **Duplicate protection.** A second entry for devices that are already set up is refused with a clear message. Checked live with the guest account.
- **Repair for a new sign-in.** When the cloud rejects the stored password, a repair appears in Home Assistant. Fixing it starts the sign-in. Covered by tests.
- **Full account name.** The entry title shows the complete account name, also for entries created earlier.
- **Lint and release.** Ruff checks and formatting pass; the release workflow builds the zip from the changelog section.

## Done since 0.4.1 (Unreleased)

- **Live updates through MQTT (read-only).** The cloud's MQTT broker delivers live values for the smart meter and the SolarFlow between the polls every 60 seconds. The integration only subscribes and never publishes. Checked: covered by unit and integration tests (`tests/test_mqtt_live.py`, `tests_ha/test_mqtt_integration.py`). This repository does not document a comparison of the live values with the app.

## Next

1. **Verification of the battery direction.** Two battery flows are named neutrally until the app and the cloud agree on a clear test (charging from PV on a sunny day).
2. **Verification of the PV channels.** PV1 to PV4 reported zero in all tests. A daylight measurement against the app decides whether the channel values are real.
3. **Guest-only setup.** The guest account works, but a second entry for the same devices is refused. Removing the main account entry first would allow a guest-only setup. This needs a decision by the owner of the installation.

## Out of scope

- Writing to the device or changing settings. The integration stays read-only.
- Local control over the network. This belongs to a different project.
