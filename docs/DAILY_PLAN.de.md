# 14-Tageplan — D0-Leseausbau und Evidenzerhebung zur SolarFlow-Steuerung

> **Historische Evidenz:** Diese Seite dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen.

> English primary version: [DAILY_PLAN.md](DAILY_PLAN.md) · Deutsche Fassung: [DAILY_PLAN.de.md](DAILY_PLAN.de.md)

Stand: 22.12.2026

## Ziel

Einen vollständigen, evidenzbasierten rein lesenden D0- und SolarFlow-Weg aufbauen. Erst danach ausschließlich anhand Live-Daten entscheiden, ob ein separates, manuell konfigurierbares SolarFlow-Steuerungsprojekt sicher ist.

Dieser Plan berechtigt nicht zu Geräteschreibzugriffen. Keine D0-Schreibprüfung ist vorgesehen. SolarFlow-Schreibzugriffe beginnen erst nach ausdrücklicher Besitzerfreigabe und Erfüllung der Freigabebedingungen.

## Umfangsgrenzen

- Die Integration `zendure_cloud` bleibt rein lesend.
- Der D0 ist ein Messgerät. Er erhält keine Steuerbefehle.
- HEMS bleibt der primäre Schreiber, sofern der Besitzer keinen dokumentierten External-Control-Modus freigibt.
- `socSet`, `minSoc` und später `inverseMaxPower` sind die einzigen künftigen Steuerungskandidaten.
- `acMode`, `inputLimit`, `outputLimit`, `smartMode`, `gridReverse`, `gridStandard`, `gridOffMode`, Lüfter-/Kalibrierungs-/Master-Felder sowie Vendor-Übergabefelder bleiben für unabhängige HA-Sollwerte abgelehnt.
- Live-Steuerungsdaten älter als 120 Sekunden sperren jede künftige Steuerungsentscheidung.
- Kein Platzhalter, kein veralteter Zählerwert und keine fehlende P1-/D0-Messung darf zum Sollwert werden.
- Zugangsdaten, Seriennummern und private Schlüssel bleiben maskiert oder lokal.

## Schnellgewinne dieser Prüfung

- Englische und deutsche Lese-/Steuerungsumfang-Dokumente ergänzt.
- Umfangsentscheidungen in API-Notizen, Roadmap und öffentlichen README-Dateien verlinkt.
- D0 als rein lesende Messquelle festgehalten.
- HEMS-bewusste Kandidaten- und Ablehnungsmatrix für den SolarFlow festgehalten.
- Evidenzvokabular und explizite No-Write-Basis ergänzt.
- MQTT-Feed-Generation-Ungültigmachung und Live-Value-Timeout-Callbacks ergänzt.
- `runtime_data` vor dem ersten Setup-Abruf zugewiesen und Diagnostics für Setup-Retries nutzbar gemacht.
- WSL-/Python-3.14-Setup, 298-Test-HAOS-Prüfung und 95-%-Integrations-/Client-Coverage-Gates ergänzt.
- Release-Preflight für Manifest-/Tag- und mehrsprachige Changelog-Konsistenz ergänzt.

## Tägliche Ausführung

| Tag | Arbeit | Ergebnis | erforderliche Evidenz | Stop- oder Freigabedingung |
|---|---|---|---|---|
| 1 | Repository, Branch, Diff, Tests und Dokumentationsumfang bestätigen. | Sauberer Diff und Quickwin-Readback. | Git-Status, Diff-Check, Teststatus. | Bei fremden oder unbeabsichtigten Änderungen stoppen. |
| 2 | D0-Erkennung mit Shared/Guest- oder Hauptkonto über die Cloud prüfen. | Konto-, HEMS- und Gerätelisten-Matrix. | D0/HEMS vorhanden oder nicht, HTTP-Code, redigierter Payload. | Keine Schreibaufrufe. |
| 3 | `device/ct/circuit/detail` prüfen. | D0-Feldkarte und Einheiten-/Scaling-Tabelle. | Zeitstempel, Gesamtleistung, Phasen, Zähler, Antwortstruktur. | Bei Identitäts- oder Einheitenwiderspruch stoppen. |
| 4 | Passives D0-Cloud-MQTT prüfen. | Themenliste und Live-Nachrichten-Mapping. | Topic-Suffix, Nachrichtenalter, Feldwerte, App-Abgleich. | Bei Broker-Autorisierung oder Topic-Konflikt stoppen. |
| 5 | Lokales D0-HTTP-Lesen prüfen. | IP-Erkennung und `/properties/report`-Snapshot. | Ein Neustart, fünf Minuten Stichprobe, Felder und Abweichung je Feld. | Bei instabilem HTTP-Modus oder Firmwareabhängigkeit stoppen. |
| 6 | Lokales D0-MQTT und historischen Export bewerten. | Empfehlung für rein lesende Kanäle. | Brokerverhalten, Reconnect, historische JSON/CSV, Zeitstempel. | Keine Broker-Konfiguration oder Schreibänderung. |
| 7 | HEMS-Basis für den SolarFlow erfassen. | Firmware-/Modell-/HEMS-Matrix. | HEMS an/aus, Heartbeat, App-Zustand, Firmware, Livewerte. | Bei nicht unterscheidbaren Stale-/HEMS-Werten stoppen. |
| 8 | Nur ein Write-Shadow-Modell bauen. | Simulierte Sollwert- und Readback-Tabelle. | Keine Netzwerkpublikation; nur Formeln und Zustandsübergänge. | Kein Geräteschreiben. |
| 9 | Besitzerprüfung und Steuerungs-Freigabeschwelle. | Lokaler signierter Freigabevermerk. | Vier-Perspektiven-Prüfung, Rollback, Stop-Bedingungen. | Bis zur ausdrücklichen Besitzerfreigabe stoppen. |
| 10 | Optional reversibler `socSet`-Canary. | Eine begrenzte Änderung und Rücklesung. | App, Cloud, HEMS, Echo, Timeout und Rücksetzung vorher. | Bei fehlendem Readback, HEMS-Konflikt oder Firmwareabweichung stoppen. |
| 11 | Optional reversibler `minSoc`-Canary. | Eine begrenzte Änderung und Rücklesung. | Harte/weiche Grenze, App-Wert, Entladeverhalten. | Bei Überschreiben durch HEMS oder unklarem Entladeverhalten stoppen. |
| 12 | Optional reversibler `inverseMaxPower`-Canary. | Eine begrenzte Leistungsgrenze und Rücklesung. | Netz, Backup, Einspeisung, App, Ausgang, Rückweg. | Bei unsicherer Einspeisung, Regionskonflikt oder fehlendem Readback stoppen. |
| 13 | 24-Stunden-Ausfall- und Rollback-Soak. | Belastbarkeitsbericht. | Cloud-/MQTT-Ausfall, Neustart, Stale-Values, HEMS-Reaktivierung, Rücksetzung. | Bei Steuerung durch veraltete Werte oder dauerhaftem Sollwert ablehnen. |
| 14 | Gremiumsprüfung mit vier Perspektiven. | Go-/No-Go-Vermerk und Roadmap-Aktualisierung. | Integrationstechnik, Live/HAOS, Security/API, Endanwenderwirkung. | Keine öffentliche oder Live-Freigabe ohne Zustimmung. |

## Evidenz je Lauf

| Feld | Pflichtangabe |
|---|---|
| Lauf-ID | Einmaliger lokaler Wert; keine Konten- oder Gerätekennung in der öffentlichen Ausgabe. |
| Datum und Zeitzone | ISO 8601 UTC plus lokale Zeitzone. |
| Hardware | Genaues Modell und Firmware. |
| HEMS-Zustand | Vor, während und nach dem Lauf. |
| Weg | Cloud-HTTP, Cloud-MQTT, lokales HTTP oder lokales MQTT. |
| Feldname | Roh- und normalisierter Feldname. |
| Einheit und Skalierung | Roheinheit, Skalierung und normalisierte Einheit. |
| App-Wert | Direkte App-Ablesung mit ungefährem Zeitstempel. |
| Integrationswert | HAOS-Entität und Zeitstempel. |
| Alter des Livewerts | Sekunden oder „nicht verfügbar“. |
| Schreibanfrage | Bis zur Besitzerfreigabe `nein`. |
| Schreibresultat | Nicht relevant, Erfolg, Timeout oder Rollback. |
| Rücklesung | App-, Cloud- oder lokaler Wert nach dem Vorgang. |
| HEMS-Konflikt | Keiner, bestätigt oder unbekannt. |
| Rücksetzung | Vorheriger Wert und erfolgreiche Wiederherstellung. |
| Evidenzstufe | `gemessen`, `live-verifiziert`, `abgeleitet`, `Hypothese` oder `unbekannt`. |
| Folgehandlung | Blocker, nächster Test oder akzeptierte Grenze. |

## Steuerungs-Freigabeschwelle

Jeder künftige Schreibversuch benötigt:

1. Exakten Firmware-/Modell-Matrixeintrag.
2. Expliziten External-Control- oder HEMS-off-Modus.
3. Einen aktiven Schreiber und keine konkurrierende App-/HEMS-Anweisung.
4. Begrenzten Sollwertbereich und festen Timeout.
5. Unabhängige D0-/P1-Netzquelle, wenn die Leistungsregelung davon abhängt.
6. Rücklesung und App-Abgleich.
7. Automatischen Neutral-/Rollback-Pfad bei Stale- oder Kommunikationsausfall.
8. Einpersonen- oder Zweipersonen-Freigabe für das Canary-Fenster.
9. Einen 24-Stunden- oder längeren Fehler-/Rollback-Soak bei wiederholtem Betrieb.

Ist ein Punkt unbekannt, lautet das Ergebnis `unbekannt`, nicht `verifiziert`, und die Steuerung bleibt gesperrt.

## Abgelehnte Steuerungsbasis

Nicht als unabhängige dynamische Kontrolle implementieren:

- `acMode`
- `inputLimit`
- `outputLimit`
- `smartMode`
- `gridReverse`
- `gridStandard`
- `gridOffMode`
- Pass-, Lüfter-, Kalibrierungs- oder Master-Felder
- Vendor-Übergabe- oder HEMS-Besitz-Felder

Diese Felder brauchen für eine spätere Wiederaufnahme eine einzelne, OEM-dokumentierte Steuerungsarchitektur.

## Abschlussdefinition

Der rein lesende D0-/SolarFlow-Teil gilt als vollständig, wenn Feld, Einheit, Frische und HEMS-Verhalten dokumentiert und reproduzierbar sind. Künftige Steuerungsarbeit gilt erst nach Live-Rücklesung, Rollback, Ausfalltest und Vier-Perspektiven-Freigabe als abgeschlossen.

## Verwandte Dokumente

- [Lese-/Steuerungsumfang](CONTROL_SCOPE.de.md)
- [Nächste Schritte](NEXT_STEPS.de.md)
- [API-Notizen](API.de.md)
- [Live-Verifikation bei deaktiviertem HEMS](HEMS_OFF_LIVE_VERIFICATION.de.md)
- [Befunde](FINDINGS.de.md)
