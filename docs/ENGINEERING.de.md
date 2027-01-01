# Engineering: Architektur, Datenfluss, Fehlerfälle und Qualitätsgate

> Deutsche Fassung · English primary: [ENGINEERING.md](ENGINEERING.md) · Français: [ENGINEERING.fr.md](ENGINEERING.fr.md) · Español: [ENGINEERING.es.md](ENGINEERING.es.md)

> **Aktuelle Umsetzung:** Commit `2e5913d`, Release-Linie `v2.1.0`, ausschließlich HTTPS-Cloud-Polling. Historische MQTT-/Live-Feed-Nachweise bleiben datiert in CHANGELOG-/Releaseabschnitten erhalten und sind nicht als aktuelle Architektur zu lesen.

## 1. Architektur

| Komponente | Datei | Aktuelle Aufgabe |
|---|---|---|
| HTTP-Client | `client/api.py` | Signierte HTTPS-`POST`-Anfragen für Login, eigene/geteilte Geräte, HEMS, SolarFlow und D0. Nur Lesen. |
| Öffentlicher App-Schlüssel/Signatur | `client/crypto.py`, `const.py` | Liest den eingebetteten öffentlichen App-Schlüssel und erstellt Signatur-Header. |
| Mapping | `client/mapping.py` | Wandelt Cloud-Felder in Messwerte mit `verified`, `derived` oder `hypothesis` um. |
| Coordinator | `coordinator.py` | Sitzung, Gerätewiederherstellung, Stale-Haltung, HEMS-Geräte, Energieintegration und Reauth-Repair. |
| Entitäten | `sensor.py`, `entity.py` | Stabile Unique IDs und Sensorbeschreibungen. Keine MQTT-/Live-Dienste. |
| Konfigurationsablauf | `config_flow.py` | Einrichtung, erneute Anmeldung, Neukonfiguration und Polloptionen. |
| Diagnostics | `diagnostics.py` | Redigierter Konfigurationseintrag und Messwert-Dump. |
| Entry-Lifecycle | `__init__.py` | Erstellt den Coordinator, führt die erste Aktualisierung aus und verwaltet das Entladen. |

Das Paket `client/` ist unabhängig von Home Assistant; `ZendureApi` verwendet die von Home Assistant bereitgestellte gemeinsame aiohttp-Sitzung.

## 2. Datenfluss

```text
Home Assistant
  -> Konfiguration/Coordinator
  -> ZendureApi.login/auth/app/token
  -> Liste eigener Geräte
  -> optional geteilte Heimsystem-/Geräteerkennung
  -> HEMS-Systemdetails
  -> SolarFlow-/D0-Detailabrufe
  -> Mapping/Evidenzklassifikation
  -> Coordinator-Daten
  -> Sensorentitäten
```

Je Poll:

1. Falls keine aktive Sitzung besteht, anmelden.
2. Liste eigener Geräte lesen.
3. Geteilte Heimsysteme lesen und nach Geräte-ID zusammenführen, eigene Geräte zuerst.
4. Bekannte unterstützte Geräte aus dem Home-Assistant-Geräteregister wiederherstellen, falls Discovery sie vorübergehend auslässt.
5. D0- und SolarFlow-Details lesen und Gerätefehler isolieren.
6. HEMS-Systemdetails lesen und Limits nur bei vollständigen Werten veröffentlichen.
7. Positive Leistung als geschätzte Batterie-/PV-Energiewerte integrieren.
8. Die 120-Sekunden-Haltegrenze nur für bekannte Detailwerte fehlgeschlagener Geräte anwenden; ein vollständiger Gerätelistenfehler macht Entitäten sofort nicht verfügbar.

## 3. Transport- und Sitzungsregeln

- HTTPS mit 30 Sekunden Timeout je Anfrage.
- Standard-Basis `https://app.zendure.tech/v2/`; eine von der Anmeldung zurückgegebene Region wird nur bei `https://`-Präfix verwendet.
- Sitzungstoken bleibt im Speicher.
- Passwort wird im Home-Assistant-Konfigurationseintrag gespeichert.
- 401 während eines Polls löst eine erneute Anmeldung und einen einzigen Wiederholungsabruf aus.
- Eine zweite Ablehnung startet Reauthentication und hält das Polling bis zur Passwortkorrektur an.
- Kein MQTT-Broker, keine Broker-Credentials, keine Live-Überlagerung und kein Publish-Pfad.

## 4. HEMS und HEMS-off-Erkennung

`hems/system/list` liest die ersten 50 sichtbaren Heimsysteme. `hems/system/detail` liefert `chargeLimit`, `dischargeLimit` und `currentLimit` für die HEMS-Entitäten.

Wenn **Zum HEMS hinzufügen** die Erkennung deaktiviert und ein bekannter SolarFlow aus Konto-/Systemlisten ausgelassen wird, ermittelt der Coordinator Modell und Geräte-ID aus dem HA-Geräteregister und ruft `device/solarFlow/detail` direkt auf. Für D0 gilt dieselbe Prinzipregel.

Eine Live-Nachprüfung mit deaktiviertem HEMS am 01.01.2027 hielt 55/55 Entitäten über mehr als 14 Stunden verfügbar. Der App-Schalterzustand war eine Nutzerangabe. HEMS-Limits waren 1200 W, 800 W und 63 A. Das belegt HA-Readback, nicht einen direkten App-/API-Mitschnitt.

## 5. Fehlerfälle

| Fehler | Aktuelles Verhalten | Wiederherstellung |
|---|---|---|
| Cloud-/Login-Netzwerktimeout | Abruf schlägt fehl; Entitäten werden im Setup-/Abrufbereich nicht verfügbar. | Nächster regulärer Abruf. |
| HTTP 401/Code 401 | Eine erneute Anmeldung und ein Wiederholungsabruf. | Reauth-Repair nach wiederholter Ablehnung. |
| Geteilter Heimsystem-/Gerätepfad | Eigene Geräte laufen weiter; Shared-Cache verfällt nach 3600 s, Shared-Pfad wird 600 s pausiert. | Nächste erfolgreiche Shared-Abfrage. |
| Ein Gerätedetail schlägt fehl | Letzte Werte höchstens 120 s halten, andere Geräte laufen weiter. | Nächstes erfolgreiches Detail. |
| Fehlstruktur eines Gerätedetails | Warnung einmal, gehaltene Werte oder nicht verfügbar. | Nächstes erfolgreiches Mapping. |
| Leere Geräteliste | Als gültig akzeptiert; bekannte Registry-Geräte werden für direkten Abruf geprüft. | Nächste erfolgreiche Liste/Details. |
| HEMS-Detail schlägt fehl | Bestehende HEMS-Werte höchstens 120 s halten, D0/SolarFlow unabhängig. | Nächstes erfolgreiches HEMS-Detail. |
| Gespeicherte Energiedaten beschädigt/nicht lesbar | Bei ungültigen Daten auf leere Totals zurücksetzen, Warnung, kein falscher Zählerlauf. | Nächster Save schreibt gültigen Zustand. |

## 6. Evidenzstatus

- `verified`: mit Zendure-App-Wert oder unabhängigem Live-Messwert verglichen.
- `derived`: berechnet oder konsistent aus der Nutzlast abgeleitet, nicht direkt app-verifiziert.
- `hypothesis`: plausibel, aber unbestätigt. Hypothesenentitäten sind standardmäßig deaktiviert.

Evidenzlabels sind in Entitäten und Diagnostics enthalten. Unit-, Mock-, Live- und Hardware-Evidenz bleiben getrennt.

## 7. Qualitätsgate

Die CI enthält Ruff, Ruff-Format, pytest, Release-Consistency, Integration-/Client-Coverage, MyPy, Hassfest, HACS-Validierung und CodeQL. Das lokale WSL-Skript läuft dieselben Kernchecks.

Mindestanforderungen:

- 224 Tests plus 5 Subtests oder die erweiterte aktuelle Suite bestehen.
- Integration- und Client-Coverage mindestens 95 %.
- Ruff, Ruff-Format und MyPy grün.
- Release-Metadaten und mehrsprachige Dokumentation konsistent.
- Keine Zugangsdaten, privaten Schlüssel, Konten, Seriennummern oder Tokens in Code, Doku oder Logs.
- Bestehende Entity Keys und Unique IDs nicht umbenennen ohne Migration und Regressionstest.

## 8. Abgelehnte oder zurückgestellte Optionen

- MQTT-Livetransport wurde entfernt; keine Wiederaufnahme ohne verifizierten Brokertrust und Maintainer-Security-Review.
- Geräteschreibzugriffe, D0-Steuerung, SolarFlow-Write und HEMS-Arbitrierung liegen außerhalb der Integration.
- Keine Vollständigkeitsbehauptung aller Gerätedaten; neue SolarFlow-Felder müssen gemappt oder ausdrücklich klassifiziert werden.
- HTTP-Polling bleibt vollständige Quelle; keine Live-Überlagerung.
- HEMS-/Shared-System-Paging ist implementiert; Regionhost-Vertrauen bleibt ohne Host-Allowlist ein offener Security-Punkt.

## 9. Lessons learned

- Einen entfernten Transport niemals als aktuelle Architektur beschreiben.
- Historische Evidenz datiert lassen und alte CHANGELOG-/Vorfallsdaten nicht still überschreiben.
- Ein Live-HA-Ergebnis beweist keinen App-Payload-Vergleich oder Cloud-Schreibzugriff.
- HEMS-off benötigt In-Memory- und Registry-Fallback, weil Discovery bekannte Geräte auslassen kann.
- Detailfehler pro Gerät isolieren und Stale-Fenster begrenzen.
- HACS-/Live-Evidenz getrennt von Source-/CI-Evidenz lesen und readback-verifizieren.

Siehe [LESSONS_LEARNED.de.md](LESSONS_LEARNED.de.md), [API.de.md](API.de.md) und [entity-catalog.de.md](entity-catalog.de.md).
