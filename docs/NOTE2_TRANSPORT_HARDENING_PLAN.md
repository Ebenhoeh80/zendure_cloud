# Note 2 transport-hardening plan (prepared 2026-12-20, not applied)

> **Historical evidence:** This page records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only.

> German version: [NOTE2_TRANSPORT_HARDENING_PLAN.de.md](NOTE2_TRANSPORT_HARDENING_PLAN.de.md). This is a preparation document. No code, tag, release, login or device action was performed.

## Best-practice baseline

- Home Assistant stores integration credentials in config entries by design. A plaintext password inside a config entry is therefore **not** by itself a defect of this integration and must not be "fixed" with custom encryption in the integration. The applicable HA best practices are: a password selector in the config flow, no password in entity attributes/logs/diagnostics, reauth instead of asking for secrets in options, and clear documentation of backup implications.
- Those points are already implemented: `config_flow.py:44-56` uses `TextSelectorType.PASSWORD`, `client/api.py` and `client/mqtt_live.py` use `repr=False` for secret fields, and `diagnostics.py:13,35-39` redacts account, password, app key, unique ID and title.
- The remaining security grade-3 item is therefore **transport**, not credential storage: `client/mqtt_live.py:33-34,80` tries plain TCP port `1883` before TLS `8883`, and `client/mqtt_live.py:92` uses the cloud token as MQTT client ID. The published 1.0.2 release enforces chain verification on the TLS path, but plain TCP remains an implicit default.

## Proposed change (requires approval)

1. Make the TLS path the preferred default: attempt `8883` with the pinned chain first; use `1883` only when the user explicitly selects a "plain MQTT" option, with a warning in the config flow translation and README.
2. Keep the TLS chain pinning and host-allowlist preflight from `v1.0.2`; do not reintroduce the encryption-only fallback present in the local pre-release checkout.
3. Keep the token as MQTT client ID only if the broker requires it; document why it is not used as a secret and ensure it never appears in diagnostics or logs.
4. Add regression tests for both paths: TLS preferred by default, plain TCP only with explicit opt-in, no secret in log output, redaction unchanged.
5. Re-run Hassfest, HACS validation, tests, coverage, Mypy and a dated, redacted HAOS readback before any new tag. Use `docs/RELEASE_PREFLIGHT.md`.

## Files and evidence anchors

| File | Relevance | Status |
|---|---|---|
| `custom_components/zendure_cloud/client/mqtt_live.py:33-34,80,88-92,247-260` | Port order, credentials, TLS branch and local `tls_verify` fallback | statically verified |
| `custom_components/zendure_cloud/config_flow.py:44-81,236-252` | Password selector, options and reload behavior | statically verified |
| `custom_components/zendure_cloud/diagnostics.py:13,35-39` | Redaction set | statically verified |
| `docs/RELEASE_STATUS_1_0_2.md` | Published vs. local drift | statically verified |
| `docs/RELEASE_PREFLIGHT.md` | Pre-tag gates | prepared, not executed |

## Why it is not applied here

Changing the default transport can change connectivity on an existing HAOS installation. That is a functional change and needs explicit approval plus a live readback. This document preserves the exact target and rollback boundary: revert the three edited source files from `HEAD` if approval is withheld; do not touch the dirty documentation branch.

## Sources

- Local code readback 2026-12-20; published release notes for `v1.0.2`; `docs/RELEASE_STATUS_1_0_2.md`.
- `reports/Qualitaetsaudit_HA-Integrationen_2026-12-20.md` and `reports/Qualitaetsanhebung_HA-Integrationen_Note2_HACS_2026-12-20.md`.
