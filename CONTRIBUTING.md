# Contributing

> English primary version: [CONTRIBUTING.md](CONTRIBUTING.md) · Deutsche Fassung: [CONTRIBUTING.de.md](CONTRIBUTING.de.md) · Version française: [CONTRIBUTING.fr.md](CONTRIBUTING.fr.md) · Versión en español: [CONTRIBUTING.es.md](CONTRIBUTING.es.md)

Thank you for wanting to improve this Home Assistant integration. Contributions are welcome.

## Before you start

- For anything bigger than a small fix, **open an issue first**, so we agree on the direction
  before you spend time on code.
- Please read the [README](README.md), and [RELEASING.md](RELEASING.md) if you are curious how
  releases work.

## Development workflow

1. Fork the repository and create a branch from `main`.
2. Make a focused change (one topic per pull request).
3. Run the checks before you push:

   ```bash
   python -m ruff check custom_components tests tests_ha
   python -m ruff format --check custom_components tests tests_ha
   python -m pytest
   ```

   **Windows test environment:** run the Home Assistant and pytest suite in **WSL2** with a Linux
   Python virtual environment. The pytest/Home Assistant plugins import `fcntl`, which is a
   POSIX-only standard-library module and is unavailable in native Windows Python. Otherwise the
   run fails with `ModuleNotFoundError: No module named 'fcntl'`.

   ```bash
   cd /mnt/c/Users/<windows-user>/OneDrive/Coding/zendure_cloud
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements-test.txt
   python -m pytest
   ```

   Do not reuse a `.venv` created by Windows Python. Keep WSL and CI on the same Linux test/runtime
   assumptions; CI is the reference for POSIX-dependent tests.

4. Add or update tests for behaviour you change, and add an entry to the section of the
   not yet released version in `CHANGELOG.md`, `CHANGELOG.de.md`, `CHANGELOG.fr.md` and `CHANGELOG.es.md`.
5. If you add or change user-visible text, update every translation file in the repository.
6. Open a pull request and describe **what** changed, **why**, and **how you tested it**
   (including the account, device or setup you used, without personal data).

## Quality bar

- Follow the [Home Assistant integration quality scale](https://developers.home-assistant.io/docs/core/integration-quality-scale/).
- Never log passwords or tokens. The bundled public app key is intentional public protocol data; do not add private keys, account credentials or device identifiers. The config entry stores the password by design (see [SECURITY.md](SECURITY.md)); do not add further storage of passwords or tokens.
- Keep dependencies out of `manifest.json` that Home Assistant already provides.

## AI-assisted contributions

AI assistants are fine to use, with these rules:

- **Say so** in the pull request or issue (for example "prepared with an AI assistant"), so
  reviewers know to look closely.
- **You are responsible** for the contribution. Read, understand and test everything you submit;
  do not send unreviewed AI output.
- **Test against real devices or the real cloud** where the change touches them. Do not claim a
  test you did not run.
- **No secrets or personal data** in prompts, logs or examples (passwords, tokens, private keys,
  account data, serial numbers, device identifiers). The bundled public app key is not a secret.

The maintainer also works with AI tools. Every change is reviewed and tested by a human before it
is released, and pull requests and issues created that way carry a note.

## Releases and versions

Version numbers follow [Semantic Versioning](https://semver.org/): a breaking change raises the
major version, a new feature the minor version, a fix the patch version. Beta builds carry a
suffix such as `0.3.0b3`. See [RELEASING.md](RELEASING.md).

## Code of conduct

Be kind and respectful. See the [code of conduct](CODE_OF_CONDUCT.md).
