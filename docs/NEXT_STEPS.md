# Next Steps

> English primary version: [NEXT_STEPS.md](NEXT_STEPS.md) · Deutsche Fassung: [NEXT_STEPS.de.md](NEXT_STEPS.de.md)

Status date: 2026-12-22

## Priority 0 — finish the release path

1. **Merge the verified TLS/documentation branch**
   - Branch: `docs/public-readme-gold`
   - Contains the verified Paho/TLS chain handling, README corrections, security/documentation synchronization and MQTT regression tests.
   - Bump the manifest to `1.0.2` before merging or releasing.
   - Run Ruff, mypy, the client suite, the HAOS suite if available, Hassfest and HACS validation.

2. **Publish v1.0.2**
   - Update `CHANGELOG.md` and all translated changelogs.
   - Run the full release workflow.
   - Verify the release ZIP, manifest version and live update entity.
   - Do not publish the 1.0.2 release while its CI gate is failing.

3. **Clean up the HACS catalog PR**
   - Keep [hacs/default#16528](https://github.com/hacs/default/pull/16528) as the only active submission.
   - Apply the required HACS labels and obtain the HACS team review.
   - Close or document the obsolete [hacs/default#16514](https://github.com/hacs/default/pull/16514) PR instead of leaving duplicate submissions.
   - Do not merge or close a public PR without explicit public-write approval.

## Priority 1 — close the 1.0 evidence gates

4. **Run a repeatable live-soak release verification**
   - Use `tools/live_soak.mjs` with a real config-entry ID.
   - Cover reload, MQTT outage/reconnect, HTTP 401/reauth, HEMS on/off, stale values and device removal/re-add.
   - Store evidence with dates and HAOS versions. The 12-cycle run is a repeatable soak, not a claim of continuous 14-day uptime.

5. **Add upgrade and migration regression coverage**
   - Test `0.9.x -> 0.10.x -> 0.11.x -> 0.12.x -> 1.0.x` migrations.
   - Verify legacy app-key compatibility, unique IDs, device/pack growth and shrink behavior.
   - Verify no duplicate or orphaned battery-pack entities after repeated reload/restart cycles.

6. **Complete independent measurement evidence**
   - Compare battery charge/discharge direction against the app.
   - Check PV2/PV4 at non-zero values.
   - Verify battery temperature units.
   - Compare `todayEnergy` and live `outputPower`/`chargePower` with app values.
   - Check grid input in more than one operating mode.

7. **Complete the HACS Marketplace update**
   - Verify 1.0.2 is visible in HAOS Update/Marketplace after HACS catalog merge.
   - Verify direct-install, update and rollback behavior.
   - Keep the working HACS PR body synchronized with successful workflow runs and the latest release.

8. **Execute the D0 read-evidence and HEMS-control plan**
    - Follow [DAILY_PLAN.md](DAILY_PLAN.md) days 1–6 for account cloud, passive MQTT and local read routes.
    - On days 7–8, record HEMS and model/firmware evidence without any device writes.
    - On days 9–14, require explicit owner approval before `socSet`, `minSoc` or `inverseMaxPower` canary work.
    - Do not introduce D0 writes or independent controls for rejected fields.

## Priority 2 — strengthen Gold and Platinum

9. **Raise test coverage per module**
   - Target more than 95% coverage for every module, not only 97% client-package coverage.
   - Add HAOS and migration harness coverage where native Windows `fcntl` issues require WSL.

10. **Replace or isolate Paho transport blocking**
   - Evaluate `aiomqtt` or another fully async MQTT implementation.
   - Preserve plain-TCP compatibility and verified TLS behavior.
   - Complete an `async-dependency` Platinum review only after actual async transport is implemented.

11. **Native-speaker translation review**
    - Review German, French and Spanish end-user strings.
    - Keep technical evidence labels consistent across all languages.

12. **Close remaining public documentation inconsistencies**
    - Mark historical 0.12.0/0.13.x statements explicitly as historical.
    - Remove stale readiness/gate wording where it contradicts the 1.0.1/1.0.2 status.
    - Keep English primary and German complete; French and Spanish should remain structurally parallel.

## Public-write approvals required

The following are external actions and must remain separate from autonomous code changes:

- HACS PR label assignment
- HACS PR review request
- HACS PR merge or close
- Issue comments or labels
- Releases or tags
- Public release comments
- GitHub branch protection changes

## Rollback rule

Do not publish a tag or merge public state until:

- Ruff and tests are green;
- Hassfest and HACS validation are green;
- the manifest version matches the tag;
- the release ZIP has been verified;
- live HEMS and MQTT behavior is still on/available;
- the prior release remains available for rollback.
