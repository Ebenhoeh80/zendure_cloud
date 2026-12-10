# Entwicklungsnotizen

> English primary version: [development-notes.md](development-notes.md)

Diese Notizen richten sich an Mitwirkende und Betreuer. Für Nutzer siehe die [README.de.md](../README.de.md).

## 1. Architektur

Das Repository hat zwei Schichten.

**Client-Bibliothek** (`custom_components/zendure_cloud/client/`):

- `crypto.py`: liest den öffentlichen App-Schlüssel (Base64, SPKI), baut die Anfragesignatur und die RSA-Verschlüsselung für die Anmeldung.
- `api.py`: HTTP-Client (`ZendureApi`), Sitzungsverwaltung, Gerätesuche, Fehlertypen `ApiError` und `AuthError`.
- `mapping.py`: wandelt Rohdaten der Cloud in `Measurement`-Objekte mit Schlüssel, Wert, Einheit, Evidenzstatus und einem kurzen Herkunftshinweis.
- `mqtt_feed.py`: Parser für Live-`/report`- und Energie-Nachrichten sowie das Routing der Themen. Durch Tests abgedeckt.
- `mqtt_live.py`: Live-Verbindung über den MQTT-Broker der Cloud (paho-mqtt). Sie abonniert nur und veröffentlicht nichts.

Das Client-Paket importiert Home Assistant nicht. So laufen die Bibliothekstests ohne Home Assistant (siehe Abschnitt 2).

**Home-Assistant-Integration** (`custom_components/zendure_cloud/`):

- `coordinator.py`: ein `DataUpdateCoordinator`, der alle 60 Sekunden abfragt (`UPDATE_INTERVAL` in `const.py`). Die blockierenden Client-Aufrufe laufen im Executor.
  - Eine Anmeldung pro Sitzung. Nicht unterstützte Gerätetypen werden übersprungen.
  - Nach der Anmeldung startet der Koordinator den MQTT-Feed, wenn die Anmeldeantwort Broker-Daten enthält. Live-Werte, die älter als 120 Sekunden sind (`MQTT_MAX_AGE_S`), werden nicht mehr verwendet. Ein ausgefallener Feed stoppt die Abfrage nicht. Schlägt die Detailabfrage eines Geräts fehl, behält es seine letzten Werte höchstens 120 Sekunden (`DETAIL_MAX_AGE_S`); danach fällt es aus dem Ergebnis, und seine Entitäten zeigen „nicht verfügbar“.
  - Lehnt die Cloud die Sitzung ab (`AuthError`), meldet sich der Koordinator einmal neu an und wiederholt die Abfrage.
  - Lehnt auch der zweite Versuch ab, löst er `ConfigEntryAuthFailed` aus. Home Assistant startet dann die Neuanmeldung.
  - Andere API- und Netzwerkfehler lösen `UpdateFailed` aus. Die Entitäten sind dann bis zur nächsten erfolgreichen Abfrage nicht verfügbar.
- `config_flow.py`: fragt Konto, Passwort und den öffentlichen App-Schlüssel ab. Vor dem Speichern prüft er Schlüssel, Anmeldung und Geräteliste. Außerdem enthält er den Schritt zur Neuanmeldung bei geändertem Passwort.
- `sensor.py`: ein Sensor pro Messschlüssel. Jeder Sensor trägt das Attribut `evidence_status`.
- `translations/`, `strings.json`: Oberflächentexte auf Englisch und Deutsch.

### Evidenzstatus

| Status | Bedeutung |
|---|---|
| `verified` | Mit dem Wert verglichen, den die Zendure-App anzeigt. |
| `derived` | Folgt aus dem Aufbau der Antwort oder aus einer konsistenten Messung. Nicht mit der App verglichen. |
| `hypothesis` | Aus Feldnamen oder Beschriftungen plausibel. Nicht geprüft. |

Hypothesen werden angelegt, aber **standardmäßig deaktiviert** (`entity_registry_enabled_default` in `sensor.py`). Gründe:

- Ihre Bedeutung (Vorzeichenkonvention, Zuordnung PV1/PV2, welche Beschriftung welchen Fluss meint) ist nicht geprüft.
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
- Version 0.13.375 unterstützt Home Assistant bis einschließlich 2026.10.4. Neuere Home-Assistant-Versionen funktionieren damit möglicherweise noch nicht. Ist eine neuere Version installiert, prüfe zuerst die Version des Testwerkzeugs.

### Kontinuierliche Integration

- `.github/workflows/tests.yml` führt `python -m pytest` auf `ubuntu-latest` mit nur Python 3.14 aus. Der Befehl startet beide Testgruppen.
- `.github/workflows/hacs.yml` führt die HACS-Validierung bei Push, bei Pull Requests und einmal pro Woche aus. Für private Repositories wird sie übersprungen.

## 3. Bekannte Grenzen

- **Tageszähler:** Der Reset der Tageszähler des Zählers (Energie heute, Einspeisung heute) wurde noch nicht beobachtet.
- **Ungeprüfte Werte:** PV-, Akku-, Netz-, Hausverbrauchs- und Off-Grid-Werte sind nicht mit der App abgeglichen. Ihr Status ist `hypothesis` oder `derived`.
- **Ausgangsgrenze:** Der Wert der Ausgangsgrenze änderte sich zwischen den Tests. Die Ursache ist nicht bekannt.
- **Eine Sitzung:** Die Cloud erlaubt pro Konto nur eine aktive App-Sitzung. Die Anmeldung der Integration meldet die Zendure-App auf dem Smartphone ab.
- **Nicht dokumentierte Endpunkte:** Zendure dokumentiert die Endpunkte und das Signaturverfahren nicht. Eine serverseitige Änderung kann die Integration ohne Ankündigung brechen.

## 4. Lehren aus der Entwicklung

- Die Domain einer Custom Integration muss unter allen installierten Custom Integrations eindeutig sein. Eine Doppelung führt zu schwer nachvollziehbaren Einrichtungsproblemen.
- Hilfsskripte für das Deployment müssen vor dem Einsatz auf die richtige Domain geprüft werden.
- Die HACS-Validierung läuft nur für öffentliche Repositories. Ein privates Repository besteht den Workflow, ohne validiert zu werden.
- Pro Config-Flow-Test nur einen Ablauf starten. Vor einem erneuten Versuch den Zustand der Home-Assistant-Testinstanz prüfen, damit ein Wiederholen nicht auf Resten eines früheren Laufs aufsetzt.

## 5. Methodenhinweis

Die Anfragesignatur und das Verhalten der Endpunkte wurden aus der öffentlich verteilten Android-App abgeleitet und gegen die Antworten der Cloud geprüft. Dieses Repository enthält keinen App-Code, keine Schlüssel und keine mitgeschnittenen Datenströme. Den öffentlichen App-Schlüssel trägt der Nutzer bei der Einrichtung ein.

Lizenz: Apache License 2.0 (siehe [LICENSE](../LICENSE)).
