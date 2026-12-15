# Releasing Zendure Cloud (read-only)

> English primary version: [RELEASING.md](RELEASING.md) · Deutsche Fassung: [RELEASING.de.md](RELEASING.de.md) · Version française: [RELEASING.fr.md](RELEASING.fr.md) · Versión en español: [RELEASING.es.md](RELEASING.es.md)

How a release is made, step by step, so it does not depend on anyone's memory. Versions follow
[Semantic Versioning](https://semver.org/): a breaking change raises the major version, a new
feature the minor version, a fix the patch version. Beta builds carry a suffix such as `0.3.0b3`.

## 1. Prepare

1. Check that everything meant for the release is merged to `main` and CI is green.
2. In `CHANGELOG.md`, `CHANGELOG.de.md`, `CHANGELOG.fr.md` and `CHANGELOG.es.md`, give the section of the new version the heading
   `## [x.y.z] - YYYY-MM-DD` (square brackets and date are required: the release workflow looks
   for exactly this heading), and start a new empty `## [Unreleased]` section above it. The English, German,
   French and Spanish sections become the multilingual release notes.
3. Set the new version in `custom_components/zendure_cloud/manifest.json` (`"version"`). The tag
   must match this value.

## 2. Check locally

```bash
python -m ruff check custom_components tests tests_ha
python -m ruff format --check custom_components tests tests_ha
python -m pytest
```

The tests in `tests_ha/` use the Home Assistant test harness, which needs Linux (see the README).
CI runs them on Linux with Python 3.14.

## 3. Pull request

Open a pull request with the changelog and version change, wait for the CI checks (workflow
`Tests` with the jobs `lint` and `test`, and the HACS validation) and merge it into `main`.

## 4. Tag

Create the tag on the merge commit of `main` and push it:

```bash
git checkout main && git pull
git tag vX.Y.Z
git push origin vX.Y.Z
```

The tag **must** be `v` plus the version in `manifest.json`. If they differ, the release workflow
fails and nothing is published.

## 5. What the workflow does

The tag starts `.github/workflows/release.yml`, which calls the shared workflow `release-zip.yml`
(version `v1`) in [`Ebenhoeh80/.github`](https://github.com/Ebenhoeh80/.github). It checks that the
tag matches the manifest version, builds `zendure_cloud.zip` (integration files at the zip root,
as HACS expects with `zip_release`), and creates or updates the GitHub release with the matching
section of `CHANGELOG.md` and the zip attached. A second job reads the section for the same version
from `CHANGELOG.de.md`, `CHANGELOG.fr.md` and `CHANGELOG.es.md` and appends each in a `<details>` block, so the release notes are multilingual.

**Pre-release:** the shared workflow marks a release as pre-release only if the tag contains a
hyphen (for example `v0.3.0-rc.1`). Beta tags such as `v0.3.0b3` contain none, so check after every
run that the release is marked as pre-release. If it is not, set it with
`gh release edit vX.Y.Z --prerelease`.

## 6. Verify the release

- The release page shows the English changelog text plus German, French and Spanish sections in `<details>` blocks and the `zendure_cloud.zip` asset.
- HACS offers the new version. If it is slow, use *Update information* on the repository in HACS.

## 7. Update and check a live system

Take a Home Assistant backup first. Then update through HACS and restart Home Assistant. Check that
the entities are available and that the diagnostics download shows the new version. Signing in
logged the Zendure app out in our tests; sign in there again afterwards (see the README).

## 8. After the release

- **Check the README on every release** (`README.md`, `README.de.md`, `README.fr.md` and `README.es.md`), and adapt it where needed:
  - It describes the release: features, limits, supported devices, version statements, and setup steps.
  - English is the primary text. German, French and Spanish are complete and equivalent: same sections, same numbering of
    the `##` headings, same warnings.
  - No internal IDs, personal paths, account names, or secrets. Values that are not confirmed are
    marked as unconfirmed.
  - Every link resolves. Every statement about timing or limits can be traced to code or a test.
- Then check `info.md`, the translations, and `docs/` against the release.
