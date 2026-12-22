# Zendure-Cloud-Dokumentation

Diese Übersicht verweist auf die gepflegte öffentliche Dokumentation der rein lesenden Home-Assistant-Integration „Zendure Cloud (read-only)“.

## Einstieg

- [Projekt-README](../README.de.md)
- [Deutsche Entitätenübersicht](entity-catalog.de.md) — Feldzuordnung und Aktivierungszustand
- [Englische Entitätenübersicht](entity-catalog.md)
- [Befunde und Evidenz](FINDINGS.de.md)
- [API-Notizen](API.de.md)
- [Lese- und Steuerungsumfang](CONTROL_SCOPE.de.md)
- [14-Tageplan](DAILY_PLAN.de.md)
- [Gold-Standard-Umsetzungsplan](../GOLD_STANDARD_PLAN.de.md)
- [Englischer Gold-Standard-Umsetzungsplan](../GOLD_STANDARD_PLAN.md)
- [1.0.3-Livegate](1.0.3_LIVE_GATE.de.md)
- [Englisches 1.0.3-Livegate](1.0.3_LIVE_GATE.md)
- [Nächste Schritte](NEXT_STEPS.de.md)
- [Engineering-Notizen](ENGINEERING.de.md)
- [Roadmap](roadmap.de.md)
- [Fehlerbehebung und Support](../SUPPORT.md)
- [Freigabestatus](1.0_RELEASE_READINESS.de.md)

## Evidenz und Aktualität

Öffentliche Aussagen erhalten die Stufen `verifiziert`, `gemessen`, `abgeleitet`, `Hypothese` oder `unbekannt`. Live-, Unit-Test-, Mock- und Hardware-Evidenz bleiben getrennt. Datum und Testumgebung werden mitgeführt, wenn ein Ergebnis veralten kann.

## Regelwerk

- Der D0 ist eine rein lesende Messquelle. Keine D0-Schreibschicht.
- `socSet`, `minSoc` und später `inverseMaxPower` sind nur getrennte Steuerungskandidaten.
- HEMS hat Vorrang. Kein paralleler Live-Sollwert in Home Assistant.
- Keine Geräteschreibprüfung ohne dokumentierte, separate Besitzerfreigabe.

## Übersetzungen und weitere Fassungen

- [Französische Befunde](FINDINGS.fr.md)
- [Spanische Befunde](FINDINGS.es.md)
- [Französische Entitätenübersicht](entity-catalog.fr.md)
- [Spanische Entitätenübersicht](entity-catalog.es.md)
- [Englische API-Notizen](API.md)
- [Englische Engineering-Notizen](ENGINEERING.md)
