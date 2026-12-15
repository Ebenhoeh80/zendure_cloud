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
- The live MQTT connection defaults to plain TCP (port 1883). The optional 0.12.0 TLS mode uses port 8883; live transport reached 8883, but certificate verification is not established and the mode is therefore encryption-only, not a verified-authentication mode. In plain TCP mode the broker password and session token travel unencrypted. In the TLS mode they are encrypted but the server certificate is not verified. The token is still used as the MQTT client ID.
  Anyone who can read the traffic between your Home Assistant host and the broker can read both.
  Whether the integration can fix this depends on whether the broker offers TLS.
- The bundled app public key is public by design. Do not post account passwords, session or broker tokens, account data, or device identifiers in issues or pull requests.
