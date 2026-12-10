# Changelog

> English primary version: [CHANGELOG.md](CHANGELOG.md)

## Unveröffentlicht

- Lizenz: Apache License 2.0 (`LICENSE`), mit Haftungs- und Markenhinweis in der README.
- Marken-Symbol: eigenes, neutrales Blitz-Symbol in `custom_components/zendure_cloud/brand/` (kein Herstellerlogo).
- Anmeldung bei der Einrichtung und Abfrage brechen nach einer Zeitgrenze ab (90 s Einrichtung, 120 s Abfrage), statt unbegrenzt zu warten. Die Einrichtung meldet „Zendure-Cloud nicht erreichbar“, der Log nennt die Stufe, die hängen blieb.

## 0.1.0b1 - 2026-12-10

Erste Beta.

- Einrichtung über den Config-Flow: Konto, Passwort und öffentlicher App-Schlüssel. Prüft vor dem Speichern Schlüssel, Anmeldung und Geräteliste.
- Neuanmeldung, wenn sich das Passwort ändert.
- Gerätesuche für Smart Meter D0 und SolarFlow 800 Pro.
- 21 Sensoren mit dem Attribut `evidence_status` (`verified`, `derived`, `hypothesis`). Nicht bestätigte Leistungsflüsse sind standardmäßig deaktiviert.
- Abfrage alle 60 Sekunden mit einer Sitzung pro Konto.
- Nur lesend: keine Schreib- oder Steuerungsanfragen.
- Tests: Client-Bibliothek (Kryptografie, Mapping, Fehlerpfade der API, MQTT-Parser) und Integrationstests für Home Assistant (Config-Flow, Einrichtung, deaktivierte Hypothesen, Neuanmeldung).
- Bekannte Grenzen: Der Tagesreset der Tageszähler des Zählers ist noch nicht beobachtet. PV-, Akku-, Netz- und Hauswerte sind nicht bestätigt.
