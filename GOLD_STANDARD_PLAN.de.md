# Gold-Standard-Umsetzungsplan

> **Historische Evidenz:** Diese Seite dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen.

> English primary version: [GOLD_STANDARD_PLAN.md](GOLD_STANDARD_PLAN.md) · Deutsche Fassung: [GOLD_STANDARD_PLAN.de.md](GOLD_STANDARD_PLAN.de.md)

Stand: 22.12.2026

Release-Kandidat: `1.0.3`

## Ziel

Gold-Niveau für Home Assistant erreichen und erhalten, ohne Funktionsverlust, öffentliche Schreibaktion, Live-Geräteschreibung oder Release-Veröffentlichung.

Die Integration bleibt rein lesend: kein MQTT-Publish, kein D0-Write, kein SolarFlow-Write und keine HEMS-Besitzübernahme.

## Gremiumsentscheidung

Die Perspektiven Integrationstechnik, Live/HEMS, Security/API und Gesamtbild kommen zur gleichen Reihenfolge:

1. lokale und HAOS-Regressionsevidenz vervollständigen;
2. Quell- und Release-Artefakte eindeutig machen;
3. MQTT/TLS und Diagnostics absichern, ohne bestehende Kompatibilität zu brechen;
4. erst danach einen frischen Live-HAOS-/HEMS-/D0-Readback durchführen;
5. Steuerungsarbeit in einem getrennten, Besitzer-freigegebenen Projekt halten.

## In diesem Durchgang umgesetzt

- WSL-/Python-3.14-Testumgebung und Wrapper.
- Vollständige HAOS-Suite: 298 Tests; reine Client-Suite: 189 Tests; Integrations-/Client-Coverage 97 %.
- MQTT-Callback-Ungültigmachung und Live-Value-Timeout-Regressionen.
- Runtime Data vor dem ersten Setup-Refresh.
- Setup-Retry-Diagnostics und Credential-Redaction-Tests.
- Release-Konsistenzskript und Tests für Manifest, Tag, Changelogs und READMEs.
- Migration-No-op-/Future-Version-Tests und Release-Preflight-Abdeckung.
- Dynamic-Device-Shrink-/Re-add- und Stale-Detail-Lifecycle-Test.
- MQTT-TLS nur mit Verifikation; `tls_verify=false` wird abgelehnt.
- Manifest verwendet die Hassfest-kompatible Mindestversion `paho-mqtt>=2.1.0`; die isolierte WSL-Testumgebung pinnt `paho-mqtt==2.1.0`.
- Breitere Diagnostics-Redaction für Session-, Broker- und Gerätekennungen.
- Kein öffentliches Tag, Release, PR, Issue oder HACS-Write.

## Nächste lokale Arbeit

| Priorität | Arbeit | Abschlussbedingung | Risiko |
|---|---|---|---|
| P0 | Migration-Matrix für Version 1 und 2, Options, Bundled/Legacy-Key und Entity-IDs. | Wiederholte Reload-/Restart-Tests grün. | Niedrig |
| P0 | Dynamic-Device-Shrink/Re-add und Pack-Growth/Shrink erweitern. | Vollflow Liste → leer → wieder da grün. | Niedrig |
| P0 | Kein Publish-/Write-Pfad in Source und Tests belegen. | Statische und Testevidenz grün. | Niedrig |
| P1 | Plain TCP als expliziten Kompatibilitätsmodus mit Warnung erhalten. | Optionstext und Dokumentation nennen TLS-/Kompatibilitätsfolgen. | Mittel |
| P1 | Abschlussprüfung auf verbleibende unsichere TLS- oder Publish-/Write-Pfade. | Negativtests beweisen keinen unsicheren TLS- oder Schreibstart. | Niedrig/Mittel |
| P1 | Wiederverwendbare Workflows und GitHub Actions auf freigegebene unveränderliche Referenzen pinnen. | Workflow-Kommentare und Pins lokal geprüft. | Mittel |
| P1 | Release-Konsistenz-/Clean-Commit-Preflight ergänzen. | Workflow startet nicht bei Manifest-/Tag-/Changelog-/Testfehlern. | Niedrig |
| P2 | Async-Paho-Transport separat evaluieren. | Eigener Branch, keine Verhaltensänderung ohne Evidenz. | Mittel/Hoch |
| P2 | Muttersprache-Review für Französisch, Deutsch und Spanisch. | Endnutzerbegriffe konsistent. | Niedrig |

## Live-Gates, die Freigabe benötigen

Ein datierter Live-Readback der bestehenden Installation steht in [1.0.3_LIVE_GATE.de.md](docs/1.0.3_LIVE_GATE.de.md). Er ist keine Candidate-Deployment-Evidenz.

- Frischer HAOS-Readback des exakten Kandidatencommits: Entry geladen, Entitäten verfügbar, MQTT-Heartbeat und Reload-Verhalten.
- HEMS an/aus sowie Stale-/Reconnect-/Reauth-Test mit einer echten Config Entry.
- D0-Erkennung und rein lesende Feldmatrix über Besitzer-, Shared- oder Gastkonto.
- Wiederholter Cloud-/MQTT-Ausfall und 24-Stunden-Wiederherstellungs-Soak.
- Unabhängige App-Vergleiche für PV, Batterie, Temperatur und Netzmodi.

Für diese Gates ist keine Live-Schreibung nötig.

## Steuerungsgrenze

Die einzigen künftigen Steuerungskandidaten sind `socSet`, `minSoc` und nachrangig `inverseMaxPower`. Sie bleiben außerhalb dieser Integration.

Abgelehnte unabhängige HA-Steuerungen:

- `acMode`
- `inputLimit`
- `outputLimit`
- `smartMode`
- `gridReverse`
- `gridStandard`
- `gridOffMode`
- Lüfter-, Kalibrierungs-, Master-Switch- und Vendor-Übergabefelder

Vor jedem künftigen Steuerung-Canary: ausdrückliche Besitzerfreigabe, HEMS-/External-Control-Modus, Firmware-/Modellmatrix, Rücklesung, begrenzter Bereich, Timeout und Rollback.

## Abschluss und Rollback

Die Umsetzung ist lokal Gold-bereit, wenn:

- WSL- und HAOS-Suiten am exakten Commit grün sind;
- Integrations- und Client-Coverage mindestens 95 % bleiben;
- Setup, Reauth, Stale, HEMS, Dynamic Devices und TLS-Regressionen grün sind;
- Release-Konsistenz, Tag und Changelogs grün sind;
- keine Secrets oder Kennungen in Logs oder Diagnostics erscheinen;
- Live-Evidenz datiert und redigiert vorliegt;
- das vorherige Release für einen Rollback verfügbar bleibt.

Dieses Dokument enthält keine Merge-, Tag-, Release-, PR-, Issue-, HACS- oder Live-Schreibaktion.
