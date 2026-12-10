# Roadmap

> Deutsche Fassung: [roadmap.de.md](roadmap.de.md)

Goal: the most reliable read-only Zendure cloud integration for Home Assistant. Every item states what is done and how it was checked.

## Done in 0.4.0-beta.1

- **Own and shared devices.** Devices that an account can see through its home system (guest or family access) are found and merged with the own devices by device id. Checked live: the guest account and the main account receive the same system and the same device ids.
- **Duplicate protection.** A second entry for devices that are already set up is refused with a clear message. Checked live with the guest account.
- **Repair for a new sign-in.** When the cloud rejects the stored password, a repair appears in Home Assistant. Fixing it starts the sign-in. Covered by tests.
- **Full account name.** The entry title shows the complete account name, also for entries created earlier.
- **Lint and release.** Ruff checks and formatting pass; the release workflow builds the zip from the changelog section.

## Next

1. **Live updates through MQTT.** The cloud also publishes live values over MQTT. Polling every 60 seconds is the main reason values look late. Prerequisite: a short analysis of the topics (already partly known) and a test on a device.
2. **Verification of the battery direction.** Two battery flows are named neutrally until the app and the cloud agree on a clear test (charging from PV on a sunny day).
3. **Verification of the PV channels.** PV1 to PV4 reported zero in all tests. A daylight measurement against the app decides whether the channel values are real.
4. **Guest-only setup.** The guest account works, but a second entry for the same devices is refused. Removing the main account entry first would allow a guest-only setup. This needs a decision by the owner of the installation.

## Out of scope

- Writing to the device or changing settings. The integration stays read-only.
- Local control over the network. This belongs to a different project.
