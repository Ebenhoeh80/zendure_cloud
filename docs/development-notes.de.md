# Entwicklungsnotizen

> English primary version: [development-notes.md](development-notes.md) · Deutsche Fassung: [development-notes.de.md](development-notes.de.md) · Version française: [development-notes.fr.md](development-notes.fr.md) · Versión en español: [development-notes.es.md](development-notes.es.md)

Diese Notizen richten sich an Mitwirkende und Betreuer. Für Nutzer siehe die [README.de.md](../README.de.md).

## 1. Architektur

Das Repository hat zwei Schichten.

**Client-Bibliothek** (`custom_components/zendure_cloud/client/`):

- `crypto.py`: verarbeitet den eingebetteten öffentlichen App-Schlüssel (Base64, SPKI), baut die Anfragesignatur und die RSA-Verschlüsselung für die Anmeldung.
- `api.py`: HTTP-Client (`ZendureApi`), Sitzungsverwaltung, Gerätesuche, Fehlertypen `ApiError` und `AuthError`.
- `mapping.py`: wandelt Rohdaten der Cloud in `Measurement`-Objekte mit Schlüssel, Wert, Einheit, Evidenzstatus und einem kurzen Herkunftshinweis.
- `mqtt_feed.py`: Parser für Live-`/report`- und Energie-Nachrichten sowie das Routing der Themen. Durch Tests abgedeckt.
- `mqtt_live.py`: Live-Verbindung über den MQTT-Broker der Cloud (paho-mqtt), standardmäßig Klartext-TCP auf Port 1883; optional TLS auf Port 8883 mit eingebettetem RootCA-/Leaf-/Issuer-/Signatur-Preflight und Paho-Kettenprüfung. Sie abonniert nur und veröffentlicht nichts.

Das Client-Paket importiert Home Assistant nicht. So laufen die Bibliothekstests ohne Home Assistant (siehe Abschnitt 2).

**Home-Assistant-Integration** (`custom_components/zendure_cloud/`):

- `coordinator.py`: ein `DataUpdateCoordinator`, der im eingestellten Intervall abfragt (Standard 60 Sekunden, `DEFAULT_POLL_INTERVAL_S` in `const.py`; Bereich 10 bis 300 Sekunden, `MIN_POLL_INTERVAL_S` und `MAX_POLL_INTERVAL_S`). Die blockierenden Client-Aufrufe laufen im Executor.
  - Eine Anmeldung pro Sitzung. Nicht unterstützte Gerätetypen werden übersprungen.
  - Nach der Anmeldung startet der Koordinator den MQTT-Feed, wenn die Anmeldeantwort Broker-Daten enthält. Live-Werte, die älter als 120 Sekunden sind (`MQTT_MAX_AGE_S`), werden nicht mehr verwendet. Ein ausgefallener Feed stoppt die Abfrage nicht. Schlägt die Detailabfrage eines Geräts fehl, behält es seine letzten Werte höchstens 120 Sekunden (`DETAIL_MAX_AGE_S`); danach fällt es aus dem Ergebnis, und seine Entitäten zeigen „nicht verfügbar“.
  - Lehnt die Cloud die Sitzung ab (`AuthError`), meldet sich der Koordinator einmal neu an und wiederholt die Abfrage.
  - Lehnt auch der zweite Versuch ab, löst er `ConfigEntryAuthFailed` aus. Home Assistant startet dann die Neuanmeldung.
  - Andere API- und Netzwerkfehler lösen `UpdateFailed` aus. Die Entitäten sind dann bis zur nächsten erfolgreichen Abfrage nicht verfügbar.
  - Eine abgelehnte Anmeldung stoppt den MQTT-Feed (`_auth_failed`), weil der Feed noch das abgelehnte Token nutzt. Die Neuanmeldung lädt den Eintrag neu.
  - Fehler sind pro Gerät isoliert. Ein API-Fehler oder unerwartete Daten in der Antwort für ein Gerät stoppen die anderen Geräte nicht. Unerwartete Daten werden einmal pro Gerät protokolliert.
  - Geteilte Geräte (Gast- oder Familienzugang): Ein Ausfall wird einmal auf Informationsebene protokolliert. Der geteilte Teil wird 10 Minuten lang nicht erneut angefragt (`SHARED_RETRY_S` in `client/api.py`). Die geteilten Geräte des letzten Erfolgs bleiben höchstens 3600 Sekunden erhalten (`SHARED_CACHE_MAX_S`).
- `config_flow.py`: fragt Konto und Passwort ab und prüft Anmeldung und Geräteliste mit dem eingebetteten App-Schlüssel. Außerdem enthält er den Schritt zur Neuanmeldung bei geändertem Passwort. Bei Version-1-Einträgen wird eine doppelte Schlüsselkopie entfernt, wenn sie dem eingebetteten Schlüssel entspricht; abweichende alte Schlüssel bleiben aus Kompatibilitätsgründen erhalten.
- `sensor.py`: ein Sensor pro Messschlüssel. Jeder Sensor trägt das Attribut `evidence_status`. Die Plattform merkt sich die eindeutigen IDs, die sie angelegt hat. Eine aus dem Entitätenregister entfernte Entität wird beim nächsten Update wieder angelegt, solange das Gerät ihren Wert liefert. `PARALLEL_UPDATES = 0`, weil die Entitäten nur Koordinatordaten lesen.
- `translations/`, `strings.json`: Oberflächentexte auf Englisch, Deutsch, Französisch und Spanisch.

### Evidenzstatus

| Status | Bedeutung |
|---|---|
| `verified` | Mit dem Wert verglichen, den die Zendure-App anzeigt. |
| `derived` | Folgt aus dem Aufbau der Antwort oder aus einer konsistenten Messung. Nicht mit der App verglichen. |
| `hypothesis` | Aus Feldnamen oder Beschriftungen plausibel. Nicht geprüft. |

Hypothesen werden angelegt, aber **standardmäßig deaktiviert** (`entity_registry_enabled_default` in `sensor.py`). Gründe:

- Ihre Bedeutung (Vorzeichenkonvention, Zuordnung der Kanäle PV2 und PV4, welche Beschriftung welchen Fluss meint) ist nicht geprüft.
- Mehrere waren während der Tests null, deshalb zeigen die Tests nicht, ob sie funktionieren.
- Automationen auf einem falschen Wert würden ohne sichtbaren Fehler auf falschen Daten handeln.

## 2. Testaufbau

Zwei Testgruppen, beide in `pytest.ini` konfiguriert (`testpaths = tests_ha tests`).

### Bibliothekstests (`tests/`)

```
pip install -r requirements-test.txt
python -m pytest tests
```

`tests/_client.py` lädt das Client-Paket direkt aus seinem Verzeichnis unter dem Namen `zendure_client`. Für diese Tests ist keine Home-Assistant-Installation nötig.

### Integrationstests (`tests_ha/`)

Die Integrationstests nutzen das Testwerkzeug von Home Assistant (`pytest-homeassistant-custom-component`). Es braucht Linux, weil es `fcntl` verwendet. Unter Windows nutzt man WSL oder eine Linux-Maschine.

- Die Abhängigkeit ist auf `pytest-homeassistant-custom-component>=0.13.375,<0.14` festgelegt.
- Version 0.13.375 wurde für die Tests verwendet. Die Angabe, sie unterstütze Home Assistant bis einschließlich 2026.10.4, ist in diesem Repository nicht belegt. Neuere Home-Assistant-Versionen funktionieren damit möglicherweise noch nicht. Ist eine neuere Version installiert, prüfe zuerst die Version des Testwerkzeugs.

### Kontinuierliche Integration

- `.github/workflows/tests.yml` führt `python -m pytest` auf `ubuntu-latest` mit nur Python 3.14 aus. Der Befehl startet beide Testgruppen.
- `.github/workflows/hacs.yml` führt die HACS-Validierung bei Push, bei Pull Requests und einmal pro Woche aus. Für private Repositories wird sie übersprungen.

## 3. Bekannte Grenzen

- **Tageszähler:** Das Zurücksetzen zur UTC-Mitte wurde am 13. und 14. Dezember 2026 live für Netzbezug und Einspeisung verifiziert. Beide Entitäten verwenden `TOTAL` mit `last_reset` um `00:00:00 UTC`; bestehende negative Langzeitstatistiken werden nicht rückwirkend umgeschrieben.
- **Nachweisgrenzen:** PV1 und PV3 sind anhand je einer App-Ablesung `verified`; PV2 und PV4 sind bei 0 W `derived`, Vergleiche bei Werten ungleich 0 stehen aus. PV-Gesamtleistung (`solarInputPower`) und Ausgang zum Haus (`outputHomePower`) sind anhand je eines ungefähr zeitgleichen App-Vergleichs `verified`; der Ausgang zum Haus ist nicht der Gesamtverbrauch oder die Akkuleistung allein. Diese Beobachtungen belegen weder eine Gleichheit von PV-Gesamtleistung und Kanälen noch die Richtung von Netzbezug oder Einspeisung.
- **Weitere Messwerte:** Die Akku-Ladeleistung ist gegen einen App-Wert (11 W beim Laden) `verified`; die Entladeleistung ist `derived`, nicht per App verifiziert. Der SolarFlow-AC-Gesamteingang (`gridInputPower`) ist aus einer Ladephase mit Messsteckdosenvergleich `derived`, nicht per App verglichen; weitere Betriebsarten bleiben offen. Akku-Leistung (Summe) und Energie heute bleiben `hypothesis`; andere ungeprüfte Felder und Tagesenergievergleiche sind offen. Die berechnete PV-Energie integriert PV1–PV4 und ist nicht mit der solaren Tagessumme der App verglichen. Siehe [FINDINGS.de.md](FINDINGS.de.md), Abschnitte 7 und 17.
- **Ausgangsgrenze:** Der Wert der Ausgangsgrenze änderte sich zwischen den Tests. Die Ursache ist nicht bekannt.
- **Eine Sitzung:** In unseren Tests meldete die Anmeldung der Integration die Zendure-App auf dem Smartphone ab.
- **Nicht dokumentierte Endpunkte:** Zendure dokumentiert die Endpunkte und das Signaturverfahren nicht. Eine serverseitige Änderung kann die Integration ohne Ankündigung brechen.

## 4. Lehren aus der Entwicklung

- Die Domain einer Custom Integration muss unter allen installierten Custom Integrations eindeutig sein. Eine Doppelung führt zu schwer nachvollziehbaren Einrichtungsproblemen.
- Hilfsskripte für das Deployment müssen vor dem Einsatz auf die richtige Domain geprüft werden.
- Die HACS-Validierung läuft nur für öffentliche Repositories. Ein privates Repository besteht den Workflow, ohne validiert zu werden.
- Pro Config-Flow-Test nur einen Ablauf starten. Vor einem erneuten Versuch den Zustand der Home-Assistant-Testinstanz prüfen, damit ein Wiederholen nicht auf Resten eines früheren Laufs aufsetzt.

## 5. Methodenhinweis

Die Anfragesignatur und das Verhalten der Endpunkte wurden aus der öffentlich verteilten Zendure-Android-App abgeleitet und gegen Cloud-Antworten geprüft. Der öffentliche RSA-Schlüssel des App-Protokolls Version 7.2.0 ist in diesem Repository enthalten; er ist ein öffentlicher Protokollwert, kein Kontozugang. Enthalten sind kein App-Code, keine privaten Schlüssel, Kontozugangsdaten oder mitgeschnittenen Datenströme. Eine serverseitige Schlüsselrotation oder Protokolländerung erfordert ein Integrationsupdate.

Lizenz: Apache License 2.0 (siehe [LICENSE](../LICENSE)).
