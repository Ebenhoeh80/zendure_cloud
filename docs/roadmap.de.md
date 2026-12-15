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

## 0.12.0-Release-Gate

1. **MQTT-Sicherheitsentscheidung.** Port 8883 und Zertifikatsprüfung live testen. Klartext-TCP 1883 bleibt bis zur Verifikation der kompatible Standard.
2. **Reauth- und Stale-State-Soak.** Passwortwechsel, HTTP-401, MQTT-Ausfall, Reconnect, Neustart und Shared-Geräte mindestens 14 Tage oder in einem gleichwertigen wiederholbaren Live-Zyklus prüfen.
3. **Migrationstest.** Legacy-App-Key, Unique IDs, Packwachs-/Schrumpf sowie veraltete Geräte prüfen.
4. **CI-Gates.** Strict Typing und Mindest-Coverage ergänzen; 98 % Client-Coverage bleibt Schutz, ersetzt aber keine Live-Verifikation.
5. **1.0.0-Gate.** 1.0.0-RC erst nach den obigen Gates und der [1.0-Release-Reifeprüfung](1.0_RELEASE_READINESS.de.md).

## Als Nächstes

1. **Prüfung der Akkurichtung.** Der Ladefluss stimmte einmal mit der App überein (11 W beim Laden). Eine natürliche AC-Ladephase wurde mit einer Messsteckdose beobachtet, ohne App-Vergleich; Laden aus PV-Überschuss ist weiterhin ungeprüft. Eine Entladung unter bekannter Last wurde noch nicht mit der App verglichen. Weitere Vergleiche bleiben offen.
2. **Prüfung der PV-Kanäle.** PV1 und PV3 stimmten bei einer Ablesung mit der App überein. PV2 und PV4 stimmten nur bei 0 W überein (eine Ablesung). Messungen bei Tageslicht gegen die App mit Werten ungleich 0 sind für alle Kanäle weiter nötig; sie entscheiden, ob die Werte echt sind.
3. **Reiner Gastbetrieb.** Das Gastkonto funktioniert, aber ein zweiter Eintrag für dieselben Geräte wird abgelehnt. Wer den Haupt-Eintrag entfernt, könnte mit dem Gastkonto allein einrichten. Das entscheidet der Besitzer der Installation.
4. **Einheit der Akku-Temperatur.** Es gibt drei Lesarten (Kelvin, Offset-Formel, reine Division durch 10). Ein Abgleich mit der App bei bekannter Temperatur entscheidet.
5. **Testabdeckung über 95 Prozent.** Mehrere Module liegen unter 95 Prozent (Koordinator, Kryptografie, MQTT-Feed).
6. **Platinum-Regeln.** Die asynchrone Abhängigkeit (paho-mqtt läuft in einem eigenen Thread) und die strikte Typisierung sind noch nicht erfüllt.
7. **Muttersprachlerprüfung der Übersetzungen.** Die Übersetzungen sind maschinell erstellt und noch nicht von Muttersprachlern geprüft.
8. **Ersatzparität für den Authorization-Cloud-Key.** Discovery/MQTT ist live verifiziert, HTTP-Bearer-/Detail-Parität wurde empirisch verworfen (`code=401`). Shared-/Guest- und Ablauf-/Widerrufsparität bleiben offen. Evidenz steht in [APP_TOKEN_EMPIRICAL_VERIFICATION.de.md](APP_TOKEN_EMPIRICAL_VERIFICATION.de.md), [LOGIN_METHOD_COMPARISON.de.md](LOGIN_METHOD_COMPARISON.de.md) und [ENTITY_LOGIN_COMPARISON.de.md](ENTITY_LOGIN_COMPARISON.de.md); Gates stehen in [APP_TOKEN_PARITY_PLAN.de.md](APP_TOKEN_PARITY_PLAN.de.md).

## Nicht im Umfang

- Schreiben auf Geräte oder Ändern von Einstellungen. Die Integration bleibt rein lesend.
- Lokale Steuerung im Netzwerk. Das gehört zu einem anderen Projekt.
