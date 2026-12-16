# Security Policy

> English primary version: [SECURITY.md](SECURITY.md) · Deutsche Fassung: [SECURITY.de.md](SECURITY.de.md) · Version française: [SECURITY.fr.md](SECURITY.fr.md) · Versión en español: [SECURITY.es.md](SECURITY.es.md)

This policy applies to this repository.

## Supported versions

Only the **latest release** receives security fixes. Please update first and check whether the
problem still exists.

## Reporting a vulnerability

1. **Do not open a public issue.**
2. Open the repository's **Security** tab and choose **Report a vulnerability**
   (GitHub private vulnerability reporting).
3. Describe what you found, how to reproduce it, which version is affected and what the impact is.

I work on this project in my free time and answer on a best-effort basis, usually within a few
days. I will work with you on a coordinated disclosure and credit you if you like.

## What is in scope

- The integration code in `custom_components/zendure_cloud` and its release zip.
- How the integration stores, logs and transmits the account password, tokens and the app public
  key.

Out of scope: vulnerabilities in the vendor's cloud service, in the devices' firmware or in Home
Assistant itself. Please report those to the respective vendor or project.

## Notes for this integration

- The account password is stored in Home Assistant's configuration storage. The public RSA app key is bundled in the integration source and release ZIP; it is public protocol data, not an account credential. Protect access to your Home Assistant configuration and backups because they contain the password.
- Passwords, tokens, account data and device identifiers must never appear in logs or
  diagnostics. The diagnostics download redacts them. If you find one that does not, that is a
  vulnerability: please report it privately.
- The live MQTT connection defaults to plain TCP (port 1883). The optional TLS mode on port 8883 performs a host/chain preflight and requires Paho to verify a certificate chain signed by the pinned Zendure EMQ RootCA. The private certificate has no public DNS SAN, so public hostname matching is disabled only after the separate host-and-chain preflight. Plain TCP credentials are not encrypted. Verified TLS protects them in transit and binds the broker chain to the pinned RootCA. The session token is still used as the MQTT client ID.
- The bundled app public key is public by design. Do not post account passwords, session or broker tokens, account data, or device identifiers in issues or pull requests.
