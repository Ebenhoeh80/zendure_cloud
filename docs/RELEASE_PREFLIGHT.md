# Pre-tag preflight checklist (prepared 2026-12-20)

> German version: [RELEASE_PREFLIGHT.de.md](RELEASE_PREFLIGHT.de.md). This checklist was prepared from the release workflow and audit evidence. It has **not** been executed as a release gate; no tag or release is created by this file.

## Purpose

`release.yml` triggers on `v*` and calls the external release workflow, but it does not declare `needs: tests`. The checklist below must be completed and dated **before** any new tag, so CI results cannot be skipped by a tag pushed from a stale branch.

## Gates

- [ ] **Version consistency.** `manifest.json`, `hacs.json`, README (all languages), CHANGELOG (all languages), readiness/roadmap status and the git tag name all declare the same version.
- [ ] **Clean source of truth.** Release is tagged from `main`, not from a dirty documentation branch. `git status --short` is clean or changes are explicitly approved and committed. `git describe --tags --exact-match HEAD` matches the intended tag.
- [ ] **Local gates on the exact commit.** `ruff check .`, formatter check, `pytest` with the configured coverage floor (95 % in `pyproject.toml`), `mypy` strict. Record counts and date.
- [ ] **HA/HACS gates.** Hassfest manifest validation and HACS validation are green on the same commit. Record run URLs and date.
- [ ] **Security gates.** CodeQL green; no credential, token, account name, certificate key or device identifier in diffs, docs, diagnostics samples or logs; `diagnostics.py` redaction test passes.
- [ ] **Runtime gates.** Read-only behavior unchanged: MQTT client subscribes only, no publish path; TLS chain pinning active, no encryption-only fallback; config-entry password handling documented.
- [ ] **Migration gate.** Regression for the `0.9 → 1.0` config-entry migration exists and passes; reload with options changes keeps entities stable.
- [ ] **Live gate.** A dated, redacted HAOS readback of the exact candidate version exists (entry loaded, entities available, heartbeat/reload behavior). Absence is recorded as `unverified`, never as green.
- [ ] **Gremium entry.** Four perspectives (integration technology, live/HAOS maturity, security/API maturity, overall picture) with evidence levels are recorded. A missing entry is not approval.
- [ ] **Catalog state.** One canonical HACS default submission is identified; duplicates are not created. Maintainer merge is recorded as external, not as local approval.
- [ ] **Rollback note.** Previous tag and rollback steps are documented before publishing.

## Evidence vocabulary

Use only: `statisch belegt`, `lokal getestet`, `live verifiziert`, `unbelegt`. Every checkbox needs a date and a path or run URL. An empty box may block a release; never translate it into green.

## Approval boundary

Completing this checklist is local work. Commits, pushes, tags, release uploads, PR/Issue comments, HACS actions, logins and device access require explicit approval.
