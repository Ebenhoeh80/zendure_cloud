# Roadmap

> English primary version: [roadmap.md](roadmap.md) · Deutsche Fassung: [roadmap.de.md](roadmap.de.md) · Version française: [roadmap.fr.md](roadmap.fr.md) · Versión en español: [roadmap.es.md](roadmap.es.md)

Goal: the most reliable read-only Zendure cloud integration for Home Assistant. Every item states what is done and how it was checked.

## Done in 0.4.0-beta.1

- **Own and shared devices.** Devices that an account can see through its home system (guest or family access) are found and merged with the own devices by device id. Maintainer test on a live instance (not reproducible from the repository): the guest account and the main account receive the same system and the same device ids.
- **Duplicate protection.** A second entry for devices that are already set up is refused with a clear message. Maintainer test with the guest account on a live instance.
- **Repair for a new sign-in.** When the cloud rejects the stored password, a repair appears in Home Assistant. Fixing it starts the sign-in. Covered by tests.
- **Full account name.** The entry title shows the complete account name, also for entries created earlier.
- **Lint and release.** Ruff checks and formatting pass; the release workflow builds the zip from the changelog section.

## Done since 0.4.1 (in 0.5.0)

- **Live updates through MQTT (read-only).** The cloud's MQTT broker delivers live values for the smart meter and the SolarFlow between the polls every 60 seconds. The integration only subscribes and never publishes. Checked: covered by unit and integration tests (`tests/test_mqtt_live.py`, `tests_ha/test_mqtt_integration.py`). This repository does not document a comparison of the live values with the app.
- **Battery flows named by direction.** `outputPackPower` is the charge power: verified against one app value (11 W while charging), and external projects agree. `packInputPower` is the discharge power: derived from external projects and one measured discharge event, not compared with the app. The battery power sum (positive = charging) stays a hypothesis.
- **Removed entities return without a restart.** An entity removed from the entity registry is created again at the next update, as long as the device delivers its value. Covered by `tests_ha/test_sensor_platform.py`.

## Next

1. **Verification of the battery direction.** The charge flow matched the app once (11 W while charging). Charging from PV surplus or from the grid has not been checked. A discharge under a known load has not been compared with the app. Both are open.
2. **Verification of the PV channels.** In the retrieved data, PV1 to PV4 were 0 (no sun, December). The channel assignment has not been checked. A daylight measurement against the app decides whether the channel values are real.
3. **Guest-only setup.** The guest account works, but a second entry for the same devices is refused. Removing the main account entry first would allow a guest-only setup. This needs a decision by the owner of the installation.

## Out of scope

- Writing to the device or changing settings. The integration stays read-only.
- Local control over the network. This belongs to a different project.
