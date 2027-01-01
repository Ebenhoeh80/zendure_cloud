# Lese- und Steuerungsumfang — D0 und SolarFlow

> **Historische Evidenz:** Diese Seite dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen.

> English primary version: [CONTROL_SCOPE.md](CONTROL_SCOPE.md) · Deutsche Fassung: [CONTROL_SCOPE.de.md](CONTROL_SCOPE.de.md)

Stand: 22.12.2026

## Zweck

Dieses Dokument trennt das Lesen von Daten vom Ändern eines Geräts. Dadurch wird nicht stillschweigend aus einer rein lesenden Integration ein Steuerungsprojekt, und zugleich wird festgehalten, welche Schreibfelder eine spätere Prüfung verdienen.

Die Integration **Zendure Cloud (read-only)** bleibt rein lesend. Sie veröffentlicht nichts über MQTT und ruft keine Schreib-Endpunkte auf. In diesem Repository ist keine Gerätesteuerung umgesetzt.

## Prüfung der Schreibmöglichkeiten — 01.01.2027 (v2.1.0)

Eine statische Prüfung des Integrationscodes v2.1.0 nach der Live-Nachprüfung mit deaktiviertem HEMS bestätigt, dass die Umsetzung weiterhin rein lesend ist:

- `client/api.py` definiert sechs Endpunktpfade: Anmeldung `auth/app/token` und die Lese-Endpunkte `productModule/device/queryDeviceListByConsumerId`, `hems/system/list`, `hems/system/detail`, `device/solarFlow/detail` und `device/ct/circuit/detail`. Alle Anfragen nutzen HTTPS-`POST` mit signierten JSON-Bodies als Transport; der Client hat keine Schreib-, Setz-, Befehls- oder Löschmethode.
- `coordinator.py` ruft nur Anmeldung, Gerätelisten und die drei Detail-/Lesemethoden auf. `__init__.py` reicht nur `Platform.SENSOR` weiter; die Integration registriert keine Home-Assistant-Dienste und stellt keine `number`-, `select`-, `switch`- oder `button`-Entitäten bereit.
- Die HEMS-Limitsensoren (`hems_charge_limit_w`, `hems_discharge_limit_w`, `hems_current_limit_a`) sind rein lesende Diagnosesensoren aus `hems/system/detail`; sie sind keine Sollwerte. Ein Endpunktpfad zum Schreiben dieser Limits ist weder bekannt noch im Code vorhanden.
- Seit v2.0.0 ist kein MQTT-Client und kein Publish-Pfad mehr in der Integration enthalten.

Der Live-Readback vom 01.01.2027 belegt nur die Leseseite bei deaktiviertem HEMS-Schalter; er ist kein Live-Schreibtest. Es wurde keine Cloud-Schreibanfrage gesendet. Ob die Cloud Schreibvorgänge für SolarFlow-Felder akzeptiert, bleibt `unbekannt`. Künftige Kandidaten und Ablehnungen bleiben unverändert: Nur `socSet`, `minSoc` und mit niedrigerer Priorität `inverseMaxPower` bleiben Kandidaten für ein separates, ausdrücklich autorisiertes manuelles Steuerungsprojekt; D0- und HEMS-Arbitrierungsschreibvorgänge bleiben abgelehnt, und jeder Schreibtest braucht die oben genannten Voraussetzungen.

## Gremiumsentscheidung — 22.12.2026

Das Gremium hat Integrationstechnik, Live-HEMS-Verhalten und Security-/API-Reife bewertet.

| Perspektive | Ergebnis |
|---|---|
| Integrationstechnik | Die rein lesende Architektur bleibt bestehen. `socSet` und `minSoc` werden live gemeldet, aber Schreib-Echo und App-Abgleich sind nicht ausreichend belegt. `inverseMaxPower` ist als Ausgangsgrenze dokumentiert, aber kein Live-Schreibbeleg liegt vor. `acMode`, `inputLimit`, `outputLimit`, `smartMode`, `gridReverse`, `gridStandard` und `gridOffMode` dürfen keine unabhängigen HA-Sollwerte werden. |
| Live-/HEMS-Reife | HEMS an/aus und Heartbeat sind live verifiziert. HEMS ist der primäre Schreiber und darf keinen zweiten Regler bekommen. Cloud-Polling und MQTT-Reconnect sind für schnelle Leistungsregelung zu langsam oder zu unsicher. |
| Security-/API-Reife | Kein Schreibvertrag, kein Geräte-Echo, kein offizielles Rechte-/Autorisierungsmodell und keine Firmware-Matrix sind verifiziert. Zugangsdaten und MQTT-Credentials brauchen eine eigene Least-Privilege-Behandlung. Keine Steuerungsumsetzung ist freigegeben. |

**Gesamturteil:** Derzeit ist keine Schreibumsetzung freigegeben. Die einzigen künftigen Steuerungskandidaten sind manuelle, separat autorisierte Konfigurationsgrenzen: `socSet`, `minSoc` und — mit niedrigerer Priorität — `inverseMaxPower`. Jeder Schreibtest braucht den HEMS-off- oder dokumentierten External-Control-Modus, Live-Readback, Firmware-Erkennung, Rückweg und ausdrückliche Freigabe des Besitzers.

## Smart Meter D0 — kein sinnvolles Schreiben

Der Smart Meter D0 ist ein Messgerät. Er meldet Netzleistung und Zählerinformationen; er ist kein Batterie- oder Wechselrichter-Controller.

| Bereich | Entscheidung |
|---|---|
| Developer Platform / Developer-MQTT | Laut Zendure-Support vom 22.12.2026 derzeit für den D0 nicht unterstützt. |
| Benutzer-/Konto-Cloud-Login | Rein lesende Cloud-Detail- und MQTT-Routen werden in diesem Projekt verwendet und reichen für D0-Messwerte aus. |
| Lokales HTTP `GET /properties/report` | Eine lokale Lesemethode wurde erfolgreich getestet; rein lesend. |
| Lokales MQTT | Mögliches Lesesignal; für die Schreibfähigkeitsbewertung nicht erforderlich. |
| `/properties/write` | Keine D0-Schreibfelder oder Steuerungszwecke dokumentiert oder verifiziert. D0-Schreibvorgänge nicht testen oder implementieren. |
| D0-Konfiguration, Reset oder Brokerwechsel | Außerhalb des Umfangs. Dafür ist eine separate, offiziell dokumentierte Zendure-Spezifikation und Sicherheitsprüfung nötig. |

### Weitere Lesemöglichkeiten prüfen

Das sind Lesekanäle oder Datenwege, keine Steuerungsanfragen:

1. **Offizieller Zendure-Cloud-Detail-Endpunkt** über den Konto-Login und `device/ct/circuit/detail`, soweit D0-Gerätereferenzen vorhanden sind.
2. **Cloud-MQTT-Messdatenstrom** mit passivem Abonnement des D0-`properties/report`-Themas, sobald Schlüssel und Geräteerkennung belastbar sind.
3. **Lokaler HTTP-Messdatenstrom** `GET /properties/report`, einschließlich Erkennung der IP und Behandlung veralteter Werte.
4. **Lokaler MQTT-Messdatenstrom**, falls Zendure ihn für die D0-Firmware dokumentiert und er bei aktiviertem HEMS verwendbar bleibt.
5. **Authorization-Cloud-Key-Weg**, um Leseparity zum Konto-Login und einen möglichen Weg ohne Passwortprüfung zu bestimmen.
6. **Historischer Datenexport** über den EU-Data-Act-Weg für Zählerstände und Zeitstempel, die möglicherweise nicht über Live-Endpunkte verfügbar sind.

Keine dieser Möglichkeiten erzeugt eine D0-Schreibfähigkeit. Die Umsetzungsreihenfolge und das Evidenzschema stehen in [DAILY_PLAN.de.md](DAILY_PLAN.de.md). Ein Data-Act-Export kann etwa für historische Abrechnung oder Kalibrierung sinnvoll sein, ersetzt aber keine Live-HA-Steuerung.

## SolarFlow 800 — primäre Schreibkandidaten

Die folgenden Felder sind nur Kandidaten für ein späteres, separates Steuerungsprojekt. Sie dürfen nicht zur rein lesenden Integration hinzugefügt werden.

| Feld | Sinn | Empfehlung | Evidenz / Begründung |
|---|---|---|---|
| `socSet` | Ziel-Ladestand | **Künftiger Steuerungskandidat** | Rohwert in 0,1-%-Schritten (1000 bedeutet 100 %). Sinnvoll als Benutzerkonfiguration. HEMS kann den Wert überschreiben. Live-App-Echo und Befehlsquittung nötig. |
| `minSoc` | Mindest-Ladestand | **Künftiger Steuerungskandidat** | Sinnvoll als Reservegrenze. Das Entladeereignis hat nicht gezeigt, dass dies eine harte Stop-Grenze ist. Live-Verhalten deshalb offen. |
| `inverseMaxPower` | maximale Wechselrichterleistung | **Künftiger Steuerungskandidat** | Sinnvoll als regionale oder sicherheitsbezogene Leistungsgrenze. Gerät und Cloud zeigten im vorhandenen Snapshot 800 W. Vor dynamischer Nutzung Netz- und Backup-Verhalten prüfen. |

Diese drei Felder sind Konfigurationen oder Grenzen, kein Grund, HEMS zu umgehen. Eine manuelle, ausdrückliche Einstellung unterscheidet sich von einer Steuerung, die den Wert jede Minute verändert.

## Gremiumsbewertung anderer Schreibfelder

### Kontext

Zendure-HEMS steuert Akku- und Netzverhalten automatisch. In dieser Konfiguration darf Home Assistant nicht als konkurrierender Live-Regler auftreten. `sf_hems_active` ist ein rein lesender Heartbeat-Indikator; kein Schreib- oder Übergabeprotokoll.

Verwendete Evidenzstufen:

- **statisch**: in Quellcode, ZenSDK-Eigenschaftsreferenz oder lokaler Dokumentation beschrieben;
- **live-verifiziert**: auf eigener Hardware oder eigener HAOS-Installation bestätigt;
- **experimentell**: einmalig oder nur unter begrenzten Bedingungen beobachtet;
- **unbelegt**: nicht demonstriert.

### Entscheidungen

| Feld | Gremiumsentscheidung | Technischer und HEMS-Hintergrund | Freigabe-Schwelle vor einer späteren Umsetzung |
|---|---|---|---|
| `acMode` | **Für HA-Livesteuerung ablehnen** | Direkter Lade-/Entlademodus ist ein zentraler HEMS-Aktuator und kann automatische Zeitsteuerung stören. | Keine Umsetzung, solange HEMS aktiv ist. |
| `inputLimit` | **Für automatische Polling-Steuerung ablehnen** | AC-Ladelimit, aber HEMS verwaltet die Ladeleistung. Andere Felder und Cloudbeobachtungen verlangen Vorsicht. | Feldbedeutung, Echo und erlaubten Bereich des konkreten Modells bestätigen. |
| `outputLimit` | **Für automatische Polling-Steuerung ablehnen** | Entlade-/Ausgangsgrenze und direkte Überschneidung mit HEMS. Nur als ausdrückliche Benutzergrenze in einem separaten Projekt erwägen. | Live-Readback, exakten Bereich, HEMS-Konflikt und Rückweg prüfen. |
| `smartMode` | **Ablehnen** | Ändert Betriebsverhalten statt einen begrenzten Sollwert. Kann Automatik und Dauerzustand beeinflussen. | Keine dynamische Nutzung; OEM-Dokumentation und reversibler Test nötig. |
| `gridReverse` | **Ablehnen** | Netz-/Einspeiseverhalten ist sicherheits- und regelrecht relevant. | Regionale Vorgaben und Live-Netztest nötig. |
| `gridStandard` | **Ablehnen** | Regionale Netzeinstellung ist keine normale Dashboard-Steuerung. | Nur Installateur/OEM-Konfiguration; keine HA-Automation. |
| `gridOffMode` | **Ablehnen** | Steuert Bypass-/Off-Grid-Verhalten und kann den normalen Betrieb unterbrechen. | OEM-Unterstützung und expliziter HEMS-off-Test. |
| `passMode` | **Unbekannt / ablehnen** | In der vorhandenen Evidenz nicht etabliert; kann Leistungswege beeinflussen. | Kein Schreibzugriff, bis Bedeutung und Bereich dokumentiert sind. |
| `buzzerSwitch`, `masterSwitch` und unbekannte Vendor-Schalter | **Ablehnen** | Geringer Nutzen für Energiekontrolle; master switching kann das System abschalten. | Keine Priorität; nur mit OEM-eindeutiger Bedeutung umsetzen. |
| `batCalTime` | **Ablehnen** | Akkukalibrierungszeit; eine öffentliche Eigenschaftsdokumentation rät ausdrücklich von unautorisierten Änderungen ab. | Nicht implementieren. |
| `Fanmode`, `Fanspeed` | **Ablehnen** | Wärme-/Servicefunktionen, keine Energieautomatik. | Nicht implementieren. |
| HEMS-Schreibflags und Vendor-Übernahmefelder | **Ablehnen** | Können Eigentümer oder HEMS-Zuständigkeit wechseln oder die automatische Steuerung überschreiben. | Nur passive HEMS-Heartbeat-/Statusmeldung behalten. |

## HEMS-Arbitrierungsregel

Die Integration darf HEMS-Aktivität melden, darf aber keine Einstellungen darüber schreiben.

Für ein späteres Steuerungsprojekt gilt mindestens:

1. **HEMS ist der primäre Schreiber**, außer der Nutzer wechselt ausdrücklich in einen dokumentierten externen Steuerungsmodus.
2. Schreibzugriffe sind standardmäßig deaktiviert.
3. Ein eigener, freigegebener Steuerungs-Schalter ist von der rein lesenden Integration getrennt.
4. Veraltete D0- oder SolarFlow-Werte stoppen die Steuerung sofort.
5. Ein Writer besitzt die Regelschleife; Home Assistant und Zendure-App dürfen keine unterschiedlichen dynamischen Werte setzen.
6. Jeder Schreibzugriff besitzt begrenzten Bereich, Timeout und Rücksetzaktion.
7. Das Ziel wird nach dem Schreiben zurückgelesen und bleibt nur nach bestätigter Übernahme freigegeben.
8. Cloud-Polling ist kein Echtzeit-Regeltransport für schnelle Leistungs-Sollwerte.

## Empfohlene Umsetzung

### Phase 1 — rein lesend bleiben

- D0-Lesepflege über Konto-Cloud, passives MQTT und lokale Report-Route verbessern, soweit unterstützt.
- Stale-, Ausfall- und HEMS-an/aus-Evidenz verbessern.
- Keine Schreibentitäten oder Dienste ergänzen.

### Phase 2 — nur manuelle Konfiguration

Nur nach ausdrücklicher Freigabe des Besitzers und Live-Verifikation:

- `socSet`
- `minSoc`
- `inverseMaxPower`

Manuelle Grenzen dürfen als Zahlenwerte oder Konfiguration angeboten werden, aber nicht als häufig laufende Automatik-Sollwerte.

### Phase 3 — keine dynamische D0-Steuerung

Der D0 bleibt ein Sensor. Seine einzige Steuerungsbeziehung bleibt indirekt: Ein anderes System kann seine Netzlesung zur Regelung eines Akkus verwenden, in einem separat autorisierten Steuerungsprojekt.

### Abgelehnte Richtung

Dynamische `acMode`-, `inputLimit`-, `outputLimit`-, `gridReverse`-, `gridStandard`-, `gridOffMode`-, Smart-Mode-, Lüfter-, Kalibrierungs- oder master-switch-Schreibvorgänge dürfen nicht als Teil des D0-/SolarFlow-Monitoringprojekts umgesetzt werden.

## Evidenz vor einer Live-Steuerung

- Firmware-Version und genaue SolarFlow-800-Modellvariante.
- HEMS-Zustand vor und nach jedem Schreibzugriff.
- Echo des Geräts oder Gerätequittung.
- App-Abgleich von `socSet`, `minSoc` und `inverseMaxPower`.
- Timeout- und Stale-State-Verhalten.
- Verhalten nach HA-Neustart und Cloud-/MQTT-Ausfall.
- Sichere Rücksetzung jeder Testkonfiguration.
- Ob die Zendure-App oder HEMS die externe Einstellung überschreibt.

Für dieses Dokument wurden keine Schreibtests durchgeführt. Jeder Test benötigt ausdrückliche Freigabe des Besitzers und muss reversibel sein.
