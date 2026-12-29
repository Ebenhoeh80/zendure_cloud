# Entwicklungsnotizen: Architektur, Datenfluss, Fehlerbilder, Qualitätsprüfungen

> **Historische Evidenz:** Diese Seite dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen.

> English primary version: [ENGINEERING.md](ENGINEERING.md) · Deutsche Fassung: [ENGINEERING.de.md](ENGINEERING.de.md) · Version française: [ENGINEERING.fr.md](ENGINEERING.fr.md) · Versión en español: [ENGINEERING.es.md](ENGINEERING.es.md)

Cloud-Schnittstelle: [API.de.md](API.de.md).

Diese Seite beschreibt, wie die Integration arbeitet: Komponenten und Datenfluss, Zeitkonstanten, Threads, was ausfallen kann und wie sie sich erholt, wie Daten eingestuft werden, welche Prüfungen laufen und welche Optionen abgelehnt wurden. Das Verhalten stammt aus dem Quellcode im Quellcode von Release 0.5.1 (zuletzt aktualisiert 2026-12-10). Messungen tragen ein Datum. Alles ohne Beleg im Code oder in einer datierten Messung ist als *unbestätigt* markiert.

## 1. Architektur und Datenfluss

### Komponenten

| Komponente | Datei | Aufgabe |
|---|---|---|
| HTTP-Client | `client/api.py` | Signierte, nur lesende Anfragen an die Cloud (Anmeldung, Geräte-Listen, Details). Nutzt die von Home Assistant geteilte aiohttp-Sitzung. |
| Schlüssel und Signatur | `client/crypto.py`, `const.py` | Verarbeitet den eingebetteten öffentlichen RSA-Schlüssel aus dem Zendure-Android-App-Protokoll und baut den Signatur-Header jeder Anfrage. Der Schlüssel ist ein öffentlicher Protokollwert, kein Zugang. |
| Live-Feed | `client/mqtt_live.py`, `client/mqtt_feed.py` | Abonniert den MQTT-Broker der Cloud mit paho-mqtt in einem eigenen Thread. Verarbeitet Nachrichten. Veröffentlicht nie. |
| Zuordnung | `client/mapping.py` | Macht aus Rohdaten `Measurement`-Objekte mit Schlüssel, Einheit und Belegstatus. |
| Coordinator | `coordinator.py` | Fragt im eingestellten Intervall ab (Standard 60 s), verwaltet die Sitzung, startet und stoppt den Live-Feed, hält Werte und löst Reparatur und erneute Anmeldung aus. |
| Entitäten | `sensor.py`, `entity.py` | Ein Sensor je Gerät und Messwertschlüssel. Verfügbarkeit und eindeutige IDs. |
| Konfigurationsablauf | `config_flow.py` | Einrichtung, erneute Anmeldung und Neukonfiguration. Prüft Schlüssel, Anmeldung und Geräte-Liste vor dem Speichern. |
| Reparaturen | `repairs.py` | Behebbares Problem `reauth_required`, wenn das gespeicherte Passwort abgelehnt wurde. |
| Diagnose | `diagnostics.py` | Download mit Messwerten und Status. Zugangsdaten und Kennungen sind geschwärzt. |
| Eintrags-Einrichtung | `__init__.py` | Legt den Coordinator an, führt die erste Aktualisierung aus und richtet die Sensor-Plattform ein. |

Das Paket `client/` importiert Home Assistant nicht. Seine Tests laufen daher ohne Home Assistant (Abschnitt 6).

### Datenfluss

```
 Home Assistant (Event-Loop)                                  Zendure-Cloud (extern)
 ---------------------------                                  ----------------------
 Konfigurationsablauf -----> ZendureApi ---- HTTPS POST ----> Anmeldung, Geräte-Listen, Details
                                  ^
 Coordinator (alle 60 s) ---------+   eine Anmeldung je Sitzung
     |  Geräte-Liste -> geteilter Pfad (wenn nicht pausiert) -> Detail je unterstütztem Gerät
     |  Zuordnung -> gehaltene Werte (max. 120 s) -> Überlagerung frischer Live-Werte (max. 120 s)
     v
 coordinator.data --------> Sensor-Entitäten (je Gerät und Schlüssel einer)
     ^
     | call_soon_threadsafe
 paho-Netzwerk-Thread <---- ZendureMqttFeed <--- TCP-Port 1883 (nur Abo) ---> Broker
 Coordinator, Anmeldung abgelehnt ----> Reparatur-Issue + Ablauf zur erneuten Anmeldung
 Diagnose-Download <---- coordinator.data + Eintragsdaten (geschwärzt)
```

Ein Abruf, Schritt für Schritt:

1. Ist keine Sitzung vorhanden, anmelden. Die Antwort enthält auch die Broker-Daten.
2. Geräte-Liste des Kontos lesen. Schlägt sie fehl, schlägt der Abruf fehl.
3. Sofern der geteilte Pfad nicht pausiert ist, Heimsysteme und deren Geräte-Listen lesen. Nach Geräte-ID zusammenführen, eigene Geräte zuerst.
4. Live-Feed starten oder neu starten, wenn sich seine Signatur geändert hat (Abschnitt 3).
5. Details jedes unterstützten Geräts (Smart Meter oder SolarFlow) anfragen, die Antwort zuordnen und bei einem Fehler die letzten Werte kurzzeitig halten (Abschnitt 4).
6. Live-MQTT-Werte überlagern, die höchstens 120 s alt sind, das Ergebnis speichern und die Entitäten aktualisieren.

Anfragen je Abruf (aus dem Code abgeleitet, nicht gemessen): normal 2 + S + D, wobei S die Anzahl der Heimsysteme auf der ersten Seite und D die Anzahl der unterstützten Geräte ist. Während der 600-s-Pause nach einem fehlgeschlagenen geteilten Pfad: 1 + D.

## 2. Zeitkonstanten

Alle Werte sind aus dem Code abgelesen.

| Konstante | Wert | Ort | Zweck |
|---|---|---|---|
| `DEFAULT_POLL_INTERVAL_S`, `MIN_POLL_INTERVAL_S`, `MAX_POLL_INTERVAL_S` | Standard 60 s, 10 s bis 300 s | `const.py` | Standard und Bereich des Abfrage-Intervalls, einstellbar unter Konfigurieren. |
| `REQUEST_TIMEOUT_S` | 30 s | `client/api.py` | Gesamt-Timeout jeder HTTP-Anfrage. |
| `VALIDATE_TIMEOUT_S` | 65 s | `const.py` | Gesamtzeit für Anmeldung und Geräte-Liste im Konfigurationsablauf. |
| `SHARED_RETRY_S` | 600 s | `client/api.py` | Pause, bevor der geteilte Pfad nach einem Fehler erneut angefragt wird. |
| `SHARED_CACHE_MAX_S` | 3600 s | `client/api.py` | Höchstalter der letzten erfolgreichen Liste geteilter Geräte, die bei Fehlern noch verwendet wird. |
| `DETAIL_MAX_AGE_S` | 120 s | `coordinator.py` | Längste Zeit, in der die letzten Werte eines Geräts nach einer fehlgeschlagenen Detail-Anfrage gehalten werden. |
| `MQTT_MAX_AGE_S` | 120 s | `coordinator.py` | Höchstalter eines Live-MQTT-Werts, der noch angezeigt wird. |
| `KEEPALIVE_S` | 30 s | `client/mqtt_live.py` | MQTT-Keepalive-Intervall. |
| `RECONNECT_MIN_S` | 1 s | `client/mqtt_live.py` | Kürzeste Wartezeit vor einem MQTT-Wiederverbindungsversuch. |
| `RECONNECT_MAX_S` | 300 s | `client/mqtt_live.py` | Längste Wartezeit zwischen MQTT-Wiederverbindungsversuchen. |

Weitere feste Werte: `MQTT_PORT` ist 1883 (`client/mqtt_live.py`). `NO_ESTIMATE_MINUTES` ist 59940 (999 h) in `client/mapping.py`; ein Restzeitwert ab diesem Wert wird als nicht verfügbar angezeigt.

## 3. Nebenläufigkeit und Lebenszyklus

- **Ein Event-Loop.** Konfigurationsablauf, Coordinator, Entitäten und Diagnose laufen im Event-Loop von Home Assistant. Der HTTP-Client ist asynchron (aiohttp). Der Coordinator-Zustand (Werte, Zeitstempel der Details, Feed-Handle) wird nur im Event-Loop geschrieben. Der einzige Executor-Job ist `feed.stop`, weil das Trennen des paho-Clients blockiert.
- **MQTT-Thread.** `client.loop_start()` startet die paho-Netzwerkschleife in einem eigenen Thread. Verbindungs- und Nachrichten-Callbacks laufen dort. Die Abonnements werden im Verbindungs-Callback gesetzt und nach jeder Wiederverbindung erneuert.
- **Übergabe an den Loop.** Eine verarbeitete Nachricht wird mit `hass.loop.call_soon_threadsafe` an `_async_apply_live` übergeben, einen Callback im Loop. Er speichert den Wert mit Zeitstempel, baut die Coordinator-Daten neu auf und benachrichtigt die Entitäten. Er ruft **nicht** `async_set_updated_data` auf, weil dadurch der 60-s-Abfragetimer bei jeder Nachricht neu startet. Der Nachrichten-Handler fängt seine Ausnahmen selbst im MQTT-Thread ab, weil eine unbehandelte Ausnahme den paho-Netzwerk-Thread und damit den Live-Feed beenden würde.
- **Feed-Signatur.** Der Feed wird nur neu gestartet, wenn sich seine Signatur ändert: (Anmeldegeneration, sortierte IDs der unterstützten Geräte). Die Anmeldegeneration steigt bei jeder Anmeldung, sodass eine neue Anmeldung einen Feed mit den neuen Broker-Daten erhält. Ein unveränderter Feed bleibt über Abrufe hinweg bestehen.
- **Stoppunkte.** Der Feed wird gestoppt (a) beim Entladen des Konfigurationseintrags (registriert mit `async_on_unload`), (b) bei geänderter Signatur und (c) bei abgelehnter Anmeldung. Im Fall (c) plant `_auth_failed` das Stoppen als Task, weil der Feed noch das abgelehnte Token nutzt. Die erneute Anmeldung lädt den Eintrag danach neu.
- **Startfehler.** Kann der Feed nicht starten, wird eine Warnung protokolliert und die Cloud-Abfrage läuft weiter. Die Signatur wird nicht gespeichert, daher versucht der nächste Abruf es erneut.
- **Reihenfolge.** Das Stoppen leert zuerst die Live-Werte und trennt dann die Verbindung. Eine Nachricht, die der MQTT-Thread vor dem Stopp übergeben hat, kann danach noch übernommen werden (Abschnitt 8).

## 4. Fehlerbilder und Erholung

| Fehlerbild | Wirkung | Erholung |
|---|---|---|
| Netzwerkfehler oder Timeout bei einer Anfrage des Abrufs | Der Abruf schlägt fehl (`UpdateFailed`). Alle Entitäten des Eintrags werden nicht verfügbar. | Der nächste Abruf nach dem Abfrage-Intervall. Innerhalb desselben Abrufs gibt es keinen Wiederholungsversuch. |
| HTTP-Fehler oder unerwarteter Antwortcode | Wie oben. Das Protokoll enthält nur den Code. | Der nächste Abruf. |
| Sitzung während eines Abrufs abgelehnt (HTTP 401 oder Code 401) | Eine neue Anmeldung und ein Wiederholungsversuch des Abrufs. | Automatisch. Wird auch der Wiederholungsversuch abgelehnt, gilt die Zeile zur erneuten Anmeldung. |
| Gespeichertes Passwort abgelehnt (bei der Anmeldung oder nach dem Wiederholungsversuch) | `ConfigEntryAuthFailed`. Reparatur-Issue `reauth_required`. Live-Feed gestoppt. Der Abruf endet. | Die Nutzerin oder der Nutzer bestätigt die Reparatur und gibt das Passwort ein. Die erneute Anmeldung lädt den Eintrag neu. |
| Anmeldeantwort ohne Zugriffstoken | Fehler mit Code 200. Der Abruf schlägt fehl. | Der nächste Abruf meldet sich erneut an. |
| Geteilter Pfad schlägt fehl (Heimsysteme oder deren Geräte-Listen) | Nur eigene Geräte werden abgefragt. Ein Info-Protokolleintrag. | Der geteilte Pfad pausiert 600 s. Bis der Cache abläuft (3600 s), wird die letzte Liste geteilter Geräte verwendet. Die Erholung wird einmal protokolliert. |
| Konto-/HEMS-Discovery lässt ein bekanntes Gerät aus | Der Coordinator behält die unterstützte Geräte-ID in der Speicherliste oder stellt sie aus dem Home-Assistant-Geräteregister wieder her. Danach wird direkt der rein lesende `meter_detail`- oder `solarFlow_detail`-Abruf versucht. | Werte werden aktualisiert, wenn der direkte Detailzugriff funktioniert. Bestehende Werte werden höchstens 120 s gehalten, wenn der Detailzugriff fehlschlägt. |
| Detail-Anfrage für ein Gerät schlägt fehl | Seine letzten Werte bleiben höchstens 120 s erhalten. Andere Geräte aktualisieren sich normal. | Die nächste erfolgreiche Detail-Anfrage. Nach 120 s sind die Entitäten des Geräts nicht verfügbar. |
| Unerwartete Struktur in der Antwort für ein Gerät | Wie oben. Eine Warnung je Gerät, die nur den Ausnahmetyp nennt. | Die nächste erfolgreiche Antwort dieses Geräts. |
| Unerwartete Einträge in der Geräte-Liste des Kontos | Einträge ohne die erwarteten Schlüssel werden stillschweigend übersprungen. | Der nächste Abruf. |
| Cloud-Abruf schlägt fehl, während weiter Live-MQTT-Werte eingehen | Live-Werte werden gespeichert, die Entitäten bleiben aber nicht verfügbar, weil der letzte Abruf fehlschlug. | Der nächste erfolgreiche Abruf. |
| MQTT-Broker lehnt die Verbindung ab oder ist nicht erreichbar | Der Abruf läuft weiter. Ablehnungen werden nur auf Debug-Ebene protokolliert. | paho wiederholt mit einer Wartezeit zwischen 1 s und 300 s. |
| MQTT-Feed kann nicht starten | Eine Warnung je Abruf. Der Abruf läuft weiter. | Der nächste Abruf versucht es erneut. |
| MQTT-Nachricht ist kein JSON oder kein JSON-Objekt | Nachricht wird ignoriert (Debug-Protokoll). | Nicht nötig. |
| Live-Wert älter als 120 s | Wird nicht angezeigt. Der Cloud-Wert wird verwendet, sofern vorhanden. Reine Live-Entitäten von SolarFlow werden nicht verfügbar. | Die nächste Live-Nachricht. |
| Anmeldeantwort ohne brauchbare Broker-Daten, oder Broker-Passwort lässt sich nicht entschlüsseln | Kein Feed. Nur Cloud-Abruf. | Die Broker-Daten werden erst bei der nächsten Anmeldung erneut gelesen. |
| Regions-URL in der Anmeldeantwort ist nicht HTTPS | Die Standard-Basis-URL wird verwendet. | Nicht nötig. |
| Konfigurationsablauf dauert länger als 65 s | Fehler `cannot_connect`. | Die Nutzerin oder der Nutzer sendet das Formular erneut. |
| Eingebetteter App-Schlüssel lässt sich nicht lesen | Einrichtungsfehler (`ConfigEntryError`). | Integration aktualisieren oder Fehler melden. |

Wenn die Geräte-Liste nicht gelesen werden kann, werden die Geräte sofort nicht verfügbar (Standard von Home Assistant). Die Haltefrist von 120 s gilt nur für eine fehlgeschlagene Detail-Anfrage eines einzelnen Geräts.

## 5. Datensemantik und Statusmodell

Jeder Messwert hat einen von drei Belegstatus. Der Status wird je Feld in `client/mapping.py` gesetzt.

| Status | Bedeutung | Entität standardmäßig aktiv |
|---|---|---|
| `verified` | Mit einem Wert verglichen, den die Zendure-App anzeigt. | ja |
| `derived` | Folgt aus dem Aufbau der Daten oder aus einer konsistenten Messung. Nicht mit der App verglichen. | ja |
| `hypothesis` | Aus Feldname oder Bezeichnung plausibel. Nicht geprüft. | nein |

Regeln:

- Der Status steht im Entitäts-Attribut `evidence_status`.
- Hypothesen-Entitäten werden deaktiviert angelegt (`entity_registry_enabled_default`, `sensor.py`). Ihr Anzeigename trägt die Markierung „(unbestätigt)“ (englisch: „(unverified)“, französisch: „(non vérifié)“, spanisch: „(no verificado)“). Die Summe der Akkuleistung ist die einzige Ausnahme: ihr Name nennt die Vorzeichenregel („Akku-Leistung (positiv = Laden)“) und trägt keine Markierung.
- Entitäten behalten Schlüssel und eindeutige ID (`<deviceId>_<key>`), wenn sich ein Anzeigename ändert.
- Ein Messwert mit dem Wert `None` macht die Entität verfügbar mit dem Zustand „unbekannt“. Fehlt der Messwert, ist die Entität nicht verfügbar.
- Akkurichtung: Fluss A (`outputPackPower`) ist die Ladeleistung und gegen einen App-Wert geprüft. Fluss B (`packInputPower`) ist die Entladeleistung, abgeleitet. Ihre Differenz ist eine Hypothese. Details: [entity-catalog.de.md](entity-catalog.de.md).
- Der Status jedes Feldes mit Begründung steht in [entity-catalog.de.md](entity-catalog.de.md). Die Belege hinter jedem Status stehen in [FINDINGS.de.md](FINDINGS.de.md).

### Messungen

| Datum | Messung | Ergebnis |
|---|---|---|
| 2026-12-10 | SolarFlow: 600-s-MQTT-Reihe (69 Nachrichten) und 11 Proben in Home Assistant im 60-s-Takt | Ein Ausgabe-Ereignis von etwa 25 s mit etwa 800 W. Alle anderen Felder konstant oder null. Kein Laden und keine Sonne beobachtet. |
| 2026-12-10 | Smart Meter: über 603 s integrierte Leistung gegen den Energiezähler | 2255 Wh integriert, 2141 Wh Zählerzuwachs: Abweichung etwa -5 %. |
| 2026-12-10 | Lokaler Lauf der Testsuite des Repositorys | 131 Tests bestanden. Ruff-Prüfung und Format-Prüfung sauber. |
| nicht aufgezeichnet | Laden, verglichen mit der App | 11 W, Status verifiziert. Quelle: [entity-catalog.de.md](entity-catalog.de.md). |
| nicht aufgezeichnet | Entlade-Ereignis | Etwa 799 W mit Spannungseinbruch. Fluss B passte; der Ladezustand stieg in derselben Minute. |
| nicht aufgezeichnet | Tagesenergiezähler bei 10 Minuten Entladung | 0,57 Wh, nicht gleich der Tagesbilanz der App. Status Hypothese. |

## 6. Qualitätsprüfungen

### Kontinuierliche Integration

| Job | Workflow | Prüfungen |
|---|---|---|
| Lint | `tests.yml` | `ruff check` und `ruff format --check` für `custom_components`, `tests` und `tests_ha`. Python 3.14. |
| Test | `tests.yml` | `pytest`, das beide Suiten ausführt. Python 3.14 auf Ubuntu. |
| HACS-Validierung | `hacs.yml` | HACS-Action (Kategorie Integration) bei Push, bei Pull Request und wöchentlich. Entfällt bei privaten Repositorys. |
| Release | `release.yml` | Zip-Release für Versions-Tags `v*`. Deutsche Release-Notizen werden aus `CHANGELOG.de.md` angehängt. |

Die Workflows enthalten keinen mypy-Schritt und keine Schwelle für die Testabdeckung.

### Testarten

- **Bibliotheks-Tests (`tests/`)** laden `client/` direkt, ohne Home Assistant. Netzwerk-Sockets werden mit `pytest-socket` gesperrt. Das API-Testmodul gibt nur für einen lokalen Testserver die Loopback-Adresse frei.
- **Integrations-Tests (`tests_ha/`)** nutzen das Test-Harness von Home Assistant, `pytest-homeassistant-custom-component` (Versionsbereich `>=0.13.375,<0.14`, Datei `requirements-test.txt`). Laut [development-notes.de.md](development-notes.de.md) braucht das Harness Linux oder WSL, weil es `fcntl` verwendet.

### Mindestanforderungen an eine Änderung

- Lint und Tests laufen in der CI durch.
- Dokumentation und CHANGELOG sind in jeder Sprachfassung aktualisiert, die das Repository hat.
- Keine Kontodaten, Geräte-Kennungen, Seriennummern, Tokens, Passwörter oder privaten Schlüssel in Code, Dokumentation, Tests oder Protokollen. Der eingebettete öffentliche App-Schlüssel ist die dokumentierte Protokollausnahme.

## 7. Abgelehnte Optionen

- **Ein zweiter Datenweg außerhalb der Zendure-Cloud.** Abgelehnt. Die Integration liest nur die Zendure-Cloud (HTTP und MQTT der Cloud). Andere Wege sind nicht implementiert, und die Roadmap ordnet die Gerätesteuerung außerhalb dieser Integration ein.
- **Abfrage nur über MQTT.** Abgelehnt. Der Live-Feed bildet drei Werte des Smart Meters und zwei SolarFlow-Felder ab (`map_mqtt_report`, `map_mqtt_energy`). Alle übrigen Entitäten brauchen das HTTP-Detail. Live-Nachrichten haben außerdem Lücken, daher ist die Abfrage die vollständige Quelle.
- **`async_set_updated_data` bei jeder MQTT-Nachricht.** Abgelehnt. Es startet den 60-s-Abfragetimer bei jeder Nachricht neu, sodass häufige Nachrichten die Cloud-Abfrage verzögern würden.
- **Anmeldung bei jeder Abfrage.** Abgelehnt. Je Konto wird eine aktive Sitzung beobachtet (siehe [API.de.md](API.de.md), Abschnitt 7). Jede Anmeldung würde die Sitzung ersetzen, und die App würde bei jeder Abfrage abgemeldet.
- **Alte Werte ohne Altersgrenze halten.** Abgelehnt. Veraltete Werte würden aktuell wirken, und Automationen würden darauf reagieren. Grenzen: 120 s für Detailwerte, 120 s für Live-Werte.
- **Gastwerte weiter als aktuell zeigen, während der geteilte Pfad ausfällt.** Abgelehnt. Gastgeräte bleiben in der Geräte-Liste, daher werden ihre Details weiter angefragt. Ihre Werte werden nach einer fehlgeschlagenen Detail-Anfrage höchstens 120 s gehalten, danach sind sie nicht verfügbar.
- **Den geteilten Pfad bei jedem Abruf nach einem Fehler erneut anfragen.** Abgelehnt. Der geteilte Teil ist optional. Der Code pausiert ihn 600 s, damit ein dauerhaft fehlschlagender Pfad nicht jede Minute zusätzliche Anfragen erzeugt.
- **Akkufluss-Felder tauschen, ohne Messung.** Abgelehnt. Ein Entlade-Ereignis widerspricht sich bei den Fluss-Werten, und ein Tausch würde Werte und Automationen ohne stützende Messung ändern.
- **Entitätsschlüssel umbenennen.** Abgelehnt. Schlüssel bilden die eindeutigen IDs (`<deviceId>_<key>`). Eine Umbenennung legt neue Entitäten an und lässt die bestehenden mit ihrem Verlauf verwaisen. Anzeigenamen dürfen sich ändern, Schlüssel nicht.

## 8. Bekannte Grenzen und offene Punkte

- **Akkurichtung.** Laden aus PV-Überschuss oder dem Netz und Entladen unter bekannter Last sind nicht gegen die App geprüft. Siehe die offenen Punkte in [entity-catalog.de.md](entity-catalog.de.md).
- **PV-Eingänge.** Alle PV-Werte waren in den bisherigen Daten null (Dezember). Die Zuordnung der Eingänge ist nicht geprüft.
- **Tagesenergie.** `todayEnergy` stimmt nicht mit der Tagesbilanz der App überein. Status Hypothese.
- **Tageszähler des Smart Meters.** Das Zurücksetzen zur UTC-Mitte wurde am 13. und 14. Dezember 2026 live verifiziert. Netzbezug und Einspeisung verwenden `TOTAL` mit `last_reset = 00:00 UTC`; bestehende negative Langzeitstatistiken werden nicht rückwirkend umgeschrieben. Ein kumulierter Wert wie `19859 kWh` entspricht `19,859 MWh` und steht für die Lebensdauer-/Zählerbasis, nicht für den heutigen oder jährlichen Verbrauch.
- **Ausgangsgrenze.** Der Wert änderte sich zwischen Tests; die Ursache ist nicht bekannt.
- **Live-Werte.** Die Richtung der Live-Werte von SolarFlow ist nicht geprüft.
- **Gast- und geteilter Zugang.** Durch einen Maintainer-Test auf einer Live-Instanz geprüft, im Repository nicht reproduzierbar.
- **Sitzungen.** Eine aktive Sitzung je Konto wird in Tests beobachtet. Nicht unabhängig geprüft.
- **MQTT-Transport.** Klartext-TCP auf Port 1883 bleibt der Kompatibilitätsstandard. Port 8883 ist optional und führt einen Preflight für erlaubte Zendure-Hosts, eingebettete private RootCA, Leaf/Issuer und RSA-Signaturen aus. Paho verlangt außerdem eine von der eingebetteten RootCA signierte Kette; der öffentliche Hostnamenabgleich ist deaktiviert, weil das Live-Zertifikat keinen öffentlichen DNS-SAN hat. Das Sitzungstoken ist die MQTT-Client-ID.
- **Seitenweise Abfrage geteilter Systeme.** Es wird nur die erste Seite der Heimsysteme (50 Einträge) gelesen.
- **Abgelehntes Token im geteilten Pfad.** Wird als Fehler des geteilten Pfads behandelt (Pause), nicht als Auslöser einer Anmeldung.
- **Keine JSON-Antwort auf die Geräte-Liste des Kontos.** Wird als „nicht erreichbar“ gemeldet.
- **Leere Geräte-Liste.** Wird als gültiges Ergebnis angenommen. Alle Entitäten werden nicht verfügbar, bis eine Liste mit Geräten eintrifft.
- **Späte Live-Nachrichten.** Eine Nachricht, die vor einem Feed-Stopp übergeben wurde, kann danach noch übernommen werden. Sie ist höchstens 120 s sichtbar. Durch Lesen des Codes gefunden, nicht nachgestellt.
- **Wiederholte Feed-Warnungen.** Ein Feed, der nicht starten kann, protokolliert je Abruf eine Warnung.

## Verwandte Dokumente

- [API.de.md](API.de.md): Cloud-Endpunkte, Felder, MQTT-Broker, Sitzungen.
- [entity-catalog.de.md](entity-catalog.de.md): Status und Begründung je Feld für die SolarFlow 800 Pro2, offene Punkte.
- [FINDINGS.de.md](FINDINGS.de.md): Beleg- und Messprotokoll zu den Daten.
