# Roadmap

> English primary version: [roadmap.md](roadmap.md)

Ziel: die zuverlässigste rein lesende Zendure-Cloud-Integration für Home Assistant. Jeder Punkt nennt, was erledigt ist und wie es geprüft wurde.

## Erledigt in 0.4.0-beta.1

- **Eigene und freigegebene Geräte.** Geräte, die ein Konto über seine Anlage sehen kann (Gast- oder Familienzugang), werden gefunden und über die Geräte-ID mit den eigenen Geräten zusammengeführt. Live geprüft: Gastkonto und Hauptkonto erhalten dieselbe Anlage und dieselben Geräte-IDs.
- **Schutz vor Doppelten.** Ein zweiter Eintrag für bereits eingerichtete Geräte wird mit klarem Hinweis abgelehnt. Live mit dem Gastkonto geprüft.
- **Reparatur bei nötiger Neuanmeldung.** Lehnt die Cloud das gespeicherte Passwort ab, erscheint eine Reparatur in Home Assistant. Mit ihr startest du die Anmeldung. Durch Tests abgedeckt.
- **Vollständiger Kontoname.** Der Eintragstitel zeigt den kompletten Kontonamen, auch bei früher angelegten Einträgen.
- **Lint und Release.** Ruff-Prüfung und Formatierung bestehen; der Release-Workflow baut das ZIP aus dem Changelog-Abschnitt.

## Seit 0.4.1 erledigt (unveröffentlicht)

- **Live-Aktualisierung über MQTT (nur lesend).** Der MQTT-Broker der Cloud liefert Live-Werte für Smart Meter und SolarFlow zwischen den Abfragen alle 60 Sekunden. Die Integration abonniert nur und veröffentlicht nichts. Geprüft: durch Unit- und Integrationstests abgedeckt (`tests/test_mqtt_live.py`, `tests_ha/test_mqtt_integration.py`). Dieses Repository dokumentiert keinen Abgleich der Live-Werte mit der App.

## Als Nächstes

1. **Prüfung der Akkurichtung.** Die beiden Akkuflüsse heißen neutral, bis App und Cloud bei einem klaren Test übereinstimmen (Laden aus PV an einem sonnigen Tag).
2. **Prüfung der PV-Kanäle.** PV1 bis PV4 lieferten in allen Tests null. Eine Messung bei Tageslicht gegen die App entscheidet, ob die Kanalwerte echt sind.
3. **Reiner Gastbetrieb.** Das Gastkonto funktioniert, aber ein zweiter Eintrag für dieselben Geräte wird abgelehnt. Wer den Haupt-Eintrag entfernt, könnte mit dem Gastkonto allein einrichten. Das entscheidet der Besitzer der Installation.

## Nicht im Umfang

- Schreiben auf Geräte oder Ändern von Einstellungen. Die Integration bleibt rein lesend.
- Lokale Steuerung im Netzwerk. Das gehört zu einem anderen Projekt.
