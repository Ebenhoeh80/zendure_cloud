# 1.0.2 release status — 2026-12-20

> **Historical evidence:** This page records the state at its original date. The MQTT live feed, the HEMS binary sensor and the live-only `sf_output_power_w`/`sf_charge_power_w` entities were removed on 2026-12-29; the integration now uses HTTPS cloud polling only.
>
> **2027-01-01 status addendum:** HACS PR `hacs/default#16805` was merged as merge commit `52c99dba44f8c54bb87c7634969c398baf586a17`; the repository is now in the HACS default catalog. This addendum does not change the historical 1.0.2 evidence.

> German version: [RELEASE_STATUS_1_0_2.de.md](RELEASE_STATUS_1_0_2.de.md). Pre-tag checklist: [RELEASE_PREFLIGHT.md](RELEASE_PREFLIGHT.md). This file is documentation only; it performs no commit, tag, release, login or device action.

## Published state

- GitHub release `v1.0.2` and tag `v1.0.2` were published on 2026-12-17; `main` and the manifest declare `1.0.2`. `quality_scale` remains `gold`; the integration is read-only (`cloud_push`, no device control paths).
- Release evidence (published release notes, 2026-12-17): Paho certificate-chain verification against the pinned EMQ RootCA is enforced, the encryption-only fallback was removed, and documentation/option translations were aligned. Hostname matching stays disabled only after the separate host-allowlist and chain preflight.
- The dated 1.0.1 evidence (12-cycle HAOS soak, live TLS chain, 88/100 gremium result) remains valid as historical evidence. It is **not** a fresh 1.0.2 live verification.
- CI readback 2026-12-20: Hassfest green on 19.12. and 20.12.; CodeQL, Tests and HACS validation last green on 18.12. No test run was repeated in this audit.
- HACS default catalog: `#16528` was closed as a stale submission on 2026-12-20 and replaced by `#16805`, which is open. There is no maintainer merge. An open PR is not a catalog listing.

## Local working copy

- Local branch `docs/public-readme-gold`, HEAD `fc2d1e9`, is dirty (four `CONTRIBUTING*.md` files modified, `docs/README.md` untracked). It is a documentation branch, **not** the release source of truth.
- Tag `v1.0.2` points at `091b9c2` on `main`, not at the local HEAD. The local MQTT client still contains a `tls_verify` fallback that the tagged release removed.
- Do not tag, publish or claim the local checkout is `v1.0.2`. Align deliberately with `main`/`v1.0.2` after approving what happens to the existing uncommitted documentation work.

## Gap to quality target 2

| Perspective | Today | Needed for 2 | Owner / gate |
|---|---|---|---|
| Integration technology | 2–3 | Resolve tag/branch drift, keep dated version text consistent | local docs, then commit approval |
| Live/HAOS maturity | 2 | One dated, redacted readback of the **current** version (entry loaded, entities available, TLS path) | live/Owner approval; no extra login without consent |
| Security/API maturity | 3 | Harden plaintext password storage handling and the plain-TCP default warning; document input validation and error paths | code-change approval |
| Overall picture | 3 | Gremium entry for 1.0.2 plus a pre-tag preflight checklist | local docs |
| HACS note | 4 | Default catalog listing via `#16805`, no duplicate submissions | maintainer decision; PR comments only with approval |

A complete risk description without code hardening is transparent, but it does not raise the security grade. The plaintext password in the config entry and the plain-TCP default remain the critical path for grade 2.

## Sources

- `https://github.com/Ebenhoeh80/zendure_cloud` (release notes, manifest, tag, workflow runs; read-only readback 2026-12-20).
- `https://github.com/hacs/default` (pull requests #16528 and #16805; read-only readback 2026-12-20).
- Local `README.md`, `CHANGELOG.md`, `docs/1.0_RELEASE_READINESS.md`, `docs/LIVE_SOAK.md`, `docs/HEMS_OFF_LIVE_VERIFICATION.md`.
- `reports/Qualitaetsaudit_HA-Integrationen_2026-12-20.md` and `reports/Qualitaetsanhebung_HA-Integrationen_Note2_HACS_2026-12-20.md`.

No passwords, tokens, account names, device identifiers or certificate keys are reproduced here.
