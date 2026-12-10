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

## Als Nächstes

1. **Prüfung der Akkurichtung.** Der Ladefluss stimmte einmal mit der App überein (11 W beim Laden). Das Laden aus PV-Überschuss oder aus dem Netz ist nicht geprüft. Eine Entladung unter bekannter Last wurde noch nicht mit der App verglichen. Beides ist offen.
2. **Prüfung der PV-Kanäle.** In den abgerufenen Daten waren PV1 bis PV4 0 (ohne Sonne, Dezember). Die Zuordnung der Kanäle ist nicht geprüft. Eine Messung bei Tageslicht gegen die App entscheidet, ob die Kanalwerte echt sind.
3. **Reiner Gastbetrieb.** Das Gastkonto funktioniert, aber ein zweiter Eintrag für dieselben Geräte wird abgelehnt. Wer den Haupt-Eintrag entfernt, könnte mit dem Gastkonto allein einrichten. Das entscheidet der Besitzer der Installation.

## Nicht im Umfang

- Schreiben auf Geräte oder Ändern von Einstellungen. Die Integration bleibt rein lesend.
- Lokale Steuerung im Netzwerk. Das gehört zu einem anderen Projekt.
