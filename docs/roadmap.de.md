# Roadmap

> English primary version: [roadmap.md](roadmap.md) · Deutsche Fassung: [roadmap.de.md](roadmap.de.md) · Version française: [roadmap.fr.md](roadmap.fr.md) · Versión en español: [roadmap.es.md](roadmap.es.md)

Ziel: die zuverlässigste rein lesende Zendure-Cloud-Integration für Home Assistant. Jeder Punkt nennt, was erledigt ist und wie es geprüft wurde.

## Erledigt in 0.4.0-beta.1

- **Eigene und freigegebene Geräte.** Geräte, die ein Konto über seine Anlage sehen kann (Gast- oder Familienzugang), werden gefunden und über die Geräte-ID mit den eigenen Geräten zusammengeführt. Betreuer-Test auf einer laufenden Instanz (im Repository nicht nachvollziehbar): Gastkonto und Hauptkonto erhalten dieselbe Anlage und dieselben Geräte-IDs.
- **Schutz vor Doppelten.** Ein zweiter Eintrag für bereits eingerichtete Geräte wird mit klarem Hinweis abgelehnt. Betreuer-Test mit dem Gastkonto auf einer laufenden Instanz.
- **Reparatur bei nötiger Neuanmeldung.** Lehnt die Cloud das gespeicherte Passwort ab, erscheint eine Reparatur in Home Assistant. Mit ihr startest du die Anmeldung. Durch Tests abgedeckt.
- **Vollständiger Kontoname.** Der Eintragstitel zeigt den kompletten Kontonamen, auch bei früher angelegten Einträgen.
- **Lint und Release.** Ruff-Prüfung und Formatierung bestehen; der Release-Workflow baut das ZIP aus dem Changelog-Abschnitt.

## Seit 0.4.1 erledigt (in 0.5.0)

- **Live-Aktualisierung über MQTT (nur lesend).** Der MQTT-Broker der Cloud liefert Live-Werte für Smart Meter und SolarFlow zwischen den Abfragen alle 60 Sekunden. Die Integration abonniert nur und veröffentlicht nichts. Geprüft: durch Unit- und Integrationstests abgedeckt (`tests/test_mqtt_live.py`, `tests_ha/test_mqtt_integration.py`). Dieses Repository dokumentiert keinen Abgleich der Live-Werte mit der App.
- **Akkuflüsse nach Richtung benannt.** `outputPackPower` ist die Ladeleistung: gegen einen App-Wert bestätigt (11 W beim Laden), externe Projekte stimmen überein. `packInputPower` ist die Entladeleistung: aus externen Projekten und einem gemessenen Entladeereignis abgeleitet, nicht mit der App verglichen. Die Akku-Leistung (Summe, positiv = Laden) bleibt eine Hypothese.
- **Entfernte Entitäten kommen ohne Neustart zurück.** Eine aus dem Entitätenregister entfernte Entität wird beim nächsten Update wieder angelegt, solange das Gerät ihren Wert liefert. Abgedeckt durch `tests_ha/test_sensor_platform.py`.

## Seit 0.6.0 erledigt (in 0.7.0)

- **Einstellbares Abfrage-Intervall.** Einstellungen > Geräte & Dienste > Zendure Cloud (read-only) > Konfigurieren, Feld „Abfrage-Intervall“. Standard 60 Sekunden, Bereich 10 bis 300 Sekunden. Gemessen bei 10, 30 und 60 Sekunden: alle Antworten erfolgreich. Die Frische der Werte ist nicht belegt (siehe [FINDINGS.de.md](FINDINGS.de.md), Abschnitt 14). Abgedeckt durch `tests_ha/test_options.py`.
- **Berechnete Energiesummen des Akkus.** „Akku geladen gesamt“ und „Akku entladen gesamt“ für das Energie-Dashboard, aus der Akku-Leistung integriert. Abgedeckt durch `tests/test_energy.py` und `tests_ha/test_energy_sensors.py`. Es sind Schätzungen, noch nicht mit der App verglichen.
- **Entfernen von Geräten, die die Cloud nicht mehr liefert.** Ein Gerät lässt sich nur entfernen, wenn die Cloud es nicht mehr liefert. Abgedeckt durch `tests_ha/test_devices.py`.
- **Übersetzbare Fehlermeldungen.** Fehlermeldungen nutzen Schlüssel im exceptions-Block. Abgedeckt durch `tests_ha/test_translations.py`, das prüft, dass jede Sprache dieselben Schlüssel hat.
- **Erkenntnisse dokumentiert.** Entitäts-IDs, die nicht zum Namen passen, stehen in der [Entitätenübersicht](entity-catalog.de.md). Die Zustandscodes des Akkus und die Intervall-Messungen stehen in [FINDINGS.de.md](FINDINGS.de.md), Abschnitte 13 und 14.

## Seit 0.7.0 erledigt (in 0.7.1)

- **Abgleich von PV1 und PV3 mit der App.** Je eine Ablesung am 2026-12-11 stimmte mit der App überein (110 zu 111 W, 125 zu 126 W). Beide sind standardmäßig aktiv. Abgedeckt durch `tests/test_mapping.py` und `tests_ha/test_integration.py`. Methode und Grenzen: [FINDINGS.de.md](FINDINGS.de.md), Abschnitt 17.

## Erledigte 1.0.1-Gates

1. **MQTT-TLS und Pinning.** Live Port 8883 mit RootCA/Leaf/Issuer/RSA-Verifikation belegt; Klartext-TCP 1883 bleibt kompatibler Standard.
2. **HEMS- und Live-Soak.** Der 12-Zyklen-HAOS-Heartbeat-/Reload-Soak ist bestanden.
3. **Migration und Stale-State.** App-Key, Unique IDs, HEMS, Geräte-Discovery und Ausfallverhalten sind regressionsabgedeckt.
4. **CI-Gates.** Ruff, Strict Typing, 95-%-Client-Coverage sowie HACS/Hassfest sind grün.
5. **Release-Reife.** Der aktuelle Stand steht in der [1.0-Release-Reifeprüfung](1.0_RELEASE_READINESS.de.md).

## In 1.0.2 abgeschlossen

1. **Durchgesetzte TLS-Transportprüfung.** Die Paho-Verbindung verlangt jetzt eine von der eingebetteten Zendure-EMQ-RootCA signierte Broker-Zertifikatskette; der Hostnamenabgleich bleibt nur nach dem separaten Host-Allowlist- und Ketten-Preflight deaktiviert, und der reine Verschlüsselungs-Fallback ist entfernt.
2. **Abgleich von Dokumentation und Testablauf.** README, SECURITY, Reifeprüfung, Roadmap, Statustexte und Windows-/WSL-Beitragshinweise sind synchronisiert.

## Als Nächstes

### Priorität 0 - Release-Nachbereitung

1. 1.0.2 auf einer laufenden HAOS-Instanz prüfen (HEMS, MQTT-Reconnect, verifiziertes TLS, Rollback auf 1.0.1) und das Ergebnis getrennt von Unit-Tests dokumentieren.
2. [hacs/default#16528](https://github.com/hacs/default/pull/16528) als einzigen aktiven HACS-Einreichungs-PR behalten; Labelsetzung und HACS-Team-Review sind externe Freigabeschritte.
3. Das Duplikat [hacs/default#16514](https://github.com/hacs/default/pull/16514) wurde am 2026-12-17 als ersetzt geschlossen; [hacs/default#16528](https://github.com/hacs/default/pull/16528) bleibt aktiv.
4. Nach dem HACS-Katalog-Merge prüfen, dass 1.0.2 in HAOS Update/Marketplace sichtbar ist, und den aktiven PR-Text synchron halten.

### Priorität 1 - 1.0-Evidenz schließen

5. Wiederholbaren Live-Soak (Reload, MQTT-Ausfall/Reconnect, HTTP-401/Reauth, HEMS an/aus, Stale-Values, Geräteslöschung/-wiederhinzufügen) mit `tools/live_soak.mjs` durchführen.
6. Migration von `0.9.x -> 0.10.x -> 0.11.x -> 0.12.x -> 1.0.x` testen; Unique IDs erhalten und doppelte oder verwaiste Pack-Entitäten vermeiden.
7. App-Vergleiche für Akku-Richtung, PV2/PV4 bei Nicht-Null-Werten, Batterie-Temperatureinheit, `todayEnergy`, Live `outputPower`/`chargePower` und Grid-Input in mehreren Betriebsarten abschließen.
8. Coverage für jedes Modul auf über 95 % erhöhen und WSL-/CI-Parität ausdrücklich prüfen.

### Priorität 2 - Gold/Platinum und Produktreife

9. Eine async MQTT-Implementierung wie `aiomqtt` evaluieren; Klartext-Kompatibilität und verifiziertes TLS erhalten.
10. Deutsche, französische und spanische Übersetzungen von Muttersprachlern prüfen.
11. Authorization-Cloud-Key-Parität erst nach live belegtem Ablauf, Widerruf, Reauth und Shared/Guest-Zugriff abschließen.
12. Roadmap, Reifeprüfung, Changelogs und öffentliche README nach jedem Release synchron halten.

## Nicht im Umfang

- Schreiben auf Geräte oder Ändern von Einstellungen. Die Integration bleibt rein lesend.
- Lokale Steuerung im Netzwerk. Das gehört zu einem anderen Projekt.
