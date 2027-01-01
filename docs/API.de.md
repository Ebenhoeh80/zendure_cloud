# Zendure-Cloud-API, wie sie die Integration nutzt

> **Historische Evidenz:** Diese Seite dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen.

> English primary version: [API.md](API.md) · Deutsche Fassung: [API.de.md](API.de.md) · Version française: [API.fr.md](API.fr.md) · Versión en español: [API.es.md](API.es.md)

Architektur und Fehlerbehandlung: [ENGINEERING.de.md](ENGINEERING.de.md).

Diese Seite beschreibt den Teil der Zendure-Cloud-Schnittstelle, den die Integration nutzt. Sie richtet sich an Nutzerinnen und Nutzer, die wissen wollen, was ihre Home-Assistant-Instanz verlässt, und an Mitwirkende am Client. Sie ist keine Spezifikation des Zendure-Dienstes.

## 1. Umfang

- Die Integration spricht nur die Zendure-Cloud an: HTTPS für Konto- und Gerätedaten und den MQTT-Broker der Cloud für Live-Werte.
- Die Cloud-Schnittstelle ist **nicht offiziell dokumentiert** von Zendure. Sie kann sich ohne Ankündigung ändern, und eine Änderung kann die Integration brechen.
- Der Client folgt dem Aufbau der Anfragen der Zendure-Android-App. Die Integration nutzt die App selbst nicht.
- **Die Integration ruft nur lesende Endpunkte auf.** Andere Endpunkte, auch solche, die Einstellungen ändern, sind hier nicht dokumentiert.
- Dieses Projekt prüft nicht, ob die Nutzungsbedingungen automatisierte Zugriffe erlauben.

## 2. Transport und Basis-URL

- Alle HTTP-Anfragen nutzen HTTPS und die HTTP-Methode POST, mit leerem Körper oder mit einem JSON-Körper.
- Standard-Basis-URL: `https://app.zendure.tech/v2/`. Der Pfad jedes Endpunkts wird angehängt.
- Die Anmeldeantwort kann einen regionalen Server nennen (`serverNodeUrl`). Die Integration nutzt ihn nur, wenn er mit `https://` beginnt. Andernfalls bleibt die Standard-Basis-URL.
- Timeout: 30 s je Anfrage (`REQUEST_TIMEOUT_S`).
- Antworten werden als UTF-8 gelesen und müssen ein JSON-Objekt sein.

## 3. Konventionen der Anfragen

### Header

Hier stehen nur die Header-Namen. Die Werte setzt der Client.

| Header | Zweck |
|---|---|
| `Accept-Language` | Sprache der Meldungen des Servers. |
| `appVersion` | Angegebene App-Version der Anfrage. Teil der signierten Daten. |
| `timestamps` | Zeitpunkt der Anfrage als Unix-Zeit in Sekunden. Teil der signierten Daten. |
| `sign` | Signatur der Anfrage. Sie leitet sich aus App-Version, Pfad und Zeitstempel ab. Das Verfahren ist hier nicht dokumentiert. |
| `style` | Fester Wert, der mit jeder Anfrage gesendet wird. Zweck nicht geklärt. |
| `Blade-Auth` | Sitzungstoken als Bearer-Token. Wird bei jeder Anfrage außer der Anmeldung gesendet. |
| `Content-Type` | JSON, nur wenn ein Körper gesendet wird. |

### Antwort-Hülle

Jede Antwort ist ein JSON-Objekt mit den Feldern `code`, `msg` und `data`.

| Bedingung | Verhalten des Clients |
|---|---|
| HTTP 401 oder `code` 401 | Sitzung nicht akzeptiert. Der Client meldet einen Authentifizierungsfehler. |
| Anderer HTTP-Status 400 oder höher | Fehler mit dem HTTP-Status. |
| `code` 200 | Erfolg. `data` wird verwendet. |
| Anderer `code` | Fehler mit dem Code. Die Servermeldung wird nicht protokolliert. |
| Kein JSON oder kein JSON-Objekt | Fehler ohne Code. |
| Zeitüberschreitung oder Netzwerkfehler | Fehler ohne Code. |

## 4. Genutzte Endpunkte

Die Pfade sind relativ zur Basis-URL. Die gelesenen Felder stehen in diesem Abschnitt und in den Abschnitten 5 und 6.

| Pfad | Zweck | Anfrage | Genutzte Antwortfelder | Gast- und geteilte Konten |
|---|---|---|---|---|
| `auth/app/token` | Anmeldung mit Konto und Passwort. | Konto, Passwort, App-Typ `Android`, Grant-Typ `password`, leerer Mandant. | `accessToken`, `serverNodeUrl`, `userId`, `iotUrl`, `iotUserName`, `iotPassword`. | Gleiche Anfrage für jeden Kontotyp. Kein eigener Codepfad. |
| `productModule/device/queryDeviceListByConsumerId` | Geräte des Kontos. | Kein Körper. | Listeneinträge: `id`, `productType`, `standard`, `productKey`, `deviceKey` und eines von `name`, `deviceName`, `productName`. | Nicht separat beobachtet. Die Ergebnisse werden mit dem geteilten Pfad über die Geräte-ID zusammengeführt. |
| `hems/system/list` | Heimsysteme, erste Seite. | `pageNum` 1, `pageSize` 50. | `records` (oder die Liste selbst): `id` jedes Systems. | Findet Systeme, die mit dem Konto geteilt sind. Maintainer-Test auf einer Live-Instanz: Gast- und Hauptkonto sehen dasselbe System. Im Repository nicht reproduzierbar. |
| `hems/system/detail` | Geräte und Einstellungen eines Heimsystems. | `id` (System-ID). | `id`, `chargeLimit`, `dischargeLimit`, `currentLimit` und `deviceList`: `deviceId`, `productType`, `standard`, `productKey`, `deviceKey` und Namensfelder. | Wie oben: im Maintainer-Test dieselben Geräte-IDs. |
| `device/solarFlow/detail` | Werte eines SolarFlow-Geräts. | `deviceId`. | Felder in Abschnitt 5. | Mit der Geräte-ID angefragt, für geteilte wie für eigene Geräte. Im Maintainer-Test als funktionierend für geteilte Geräte berichtet. Im Repository ist keine Antwort festgehalten (unbestätigt). |
| `device/ct/circuit/detail` | Werte eines Smart Meters. | `deviceId`. | `totalPower`, `totalActiveEnergy`, `totalReverseEnergy`, `circuits` (Abschnitt 5). | Wie oben (unbestätigt). |

Die Anmeldeantwort enthält außerdem `userId`. Die Integration nutzt ihn als eindeutige ID des Konfigurationseintrags.

Die Anmeldeantwort enthält `accessToken` (das Sitzungstoken) und `iotPassword`. Das Passwort für den MQTT-Broker kommt verschlüsselt zurück. Die Integration verarbeitet es mit dem eingebetteten öffentlichen RSA-Schlüssel aus dem Zendure-Android-App-Protokoll. Der Schlüssel ist ein öffentlicher Protokollwert, kein Kontozugang; das Verfahren ist hier nicht dokumentiert.

## 5. Feld-Referenz

Die Statuswerte folgen [entity-catalog.de.md](entity-catalog.de.md) und `client/mapping.py`. „Roh“ bedeutet der Wert, wie ihn die Cloud sendet. Die Einheiten der Rohwerte ergeben sich aus der Skalierung im Code, sofern nicht anders angegeben.

### Smart Meter (`device/ct/circuit/detail` und MQTT-Report)

| Feld | Rohe Einheit und Skalierung | Entitätsschlüssel | Status |
|---|---|---|---|
| `totalPower` | W | `meter_power_w` | abgeleitet |
| `totalActiveEnergy` | Durch 1000 geteilt, angezeigt als kWh | `meter_energy_total_kwh` | abgeleitet |
| `totalReverseEnergy` | Durch 1000 geteilt, angezeigt als kWh | `meter_export_total_kwh` | abgeleitet |
| `circuits[].circuitNo` mit `circuits[].gridPower` | W, je Kreis 1 bis 3 | `meter_phase1_w` bis `meter_phase3_w` | abgeleitet |
| `circuits[].gridEnergy` (Summe aller Kreise) | Durch 1000 geteilt, angezeigt als kWh | `meter_energy_today_kwh` | abgeleitet. Rücksetzung zur UTC-Mitte beobachtet (01:00 CET / 02:00 CEST). |
| `circuits[].reverseEnergy` (Summe aller Kreise) | Durch 1000 geteilt, angezeigt als kWh | `meter_export_today_kwh` | abgeleitet. Rücksetzung zur UTC-Mitte beobachtet (01:00 CET / 02:00 CEST). |

### SolarFlow (`device/solarFlow/detail`)

| Feld | Rohe Einheit und Skalierung | Entitätsschlüssel | Status |
|---|---|---|---|
| `electricLevel` | % | `sf_soc_percent` | abgeleitet |
| `minSoc` | Durch 10 geteilt, angezeigt als % | `sf_soc_min_percent` | abgeleitet |
| `socSet` | Durch 10 geteilt, angezeigt als % | `sf_soc_set_percent` | abgeleitet |
| `packDataList[].maxTemp` | Durch 10 geteilt, angezeigt als °C. Höchster Wert über alle Packs. | `sf_pack_temperature_c` | abgeleitet (Einheit aus der lokalen Offset-Formel plausibel, nicht per App bestätigt) |
| `outputLimit` | W | `sf_output_limit_w` | abgeleitet |
| `inverseMaxPower` | W | `sf_inverse_max_power_w` | abgeleitet |
| `outputPower` | W | `sf_output_power_w` | hypothesis (am 31.12.2026 aus HTTPS wiederhergestellt; Live-Wert 0 während Ladung; Diagnose und standardmäßig deaktiviert) |
| `chargePower` | W | `sf_charge_power_w` | hypothesis (am 31.12.2026 aus HTTPS wiederhergestellt; Live-Wert 0 während Ladung; Diagnose und standardmäßig deaktiviert) |
| `pvNum` | Anzahl | `sf_pv_num` | abgeleitet |
| `solarInputPower` | W | `sf_pv_power_w` | verifiziert (ein ungefähr zeitgleicher App-Vergleich am 2026-12-11 gegen 09:15: 266 W gegen direkte Entität 270 W; Recorder 09:15:10) |
| `pvPower1`, `pvPower3` | W | `sf_pv1_power_w`, `sf_pv3_power_w` | verifiziert (eine App-Ablesung, 2026-12-11) |
| `pvPower2`, `pvPower4` | W | `sf_pv2_power_w`, `sf_pv4_power_w` | abgeleitet (0 W stimmte überein, Werte ungleich 0 noch nicht verglichen, 2026-12-11) |
| `outputPackPower` (Fluss A) | W. Ladeleistung. | `sf_pack_output_power_w` | verifiziert (ein App-Vergleich) |
| `packInputPower` (Fluss B) | W. Entladeleistung. | `sf_pack_input_power_w` | abgeleitet |
| Fluss A minus Fluss B | W. Positiv beim Laden. | `sf_battery_power_w` | Hypothese |
| `gridInputPower` | W. SolarFlow-AC-Eingang, nicht Netzeinspeisung oder gesamter Hausnetzbezug. | `sf_grid_input_w` | abgeleitet (eine Ladebeobachtung am 2026-12-11 gegen 16:38:20: 1000 W gegen Messsteckdose ca. 999,7 W; kein App-Vergleich) |
| `outputHomePower` | W. Ausgang zum Haus, nicht Gesamtverbrauch oder Akkuleistung allein. | `sf_home_power_w` | verifiziert (ein ungefähr zeitgleicher App-Vergleich am 2026-12-11 gegen 09:15: 202 W gegen direkte HA-Entität 203 W; keine Prüfung der Netzrichtung) |
| `gridOffPower` | W | `sf_off_grid_w` | abgeleitet (Geräte- und Tagesenergiesachbezug; kein Leistungsvergleich) |
| `gridOffPower2` | W | nicht zugeordnet | am Gerät nicht vorhanden |
| `acOutputPower` | W | `sf_ac_output_power_w` | Hypothese |
| `dcOutputPower` | W | `sf_dc_output_power_w` | Hypothese |
| `invOutputPower` | W | `sf_inverter_output_power_w` | Hypothese |
| `chargeAvailPower` | W | `sf_charge_available_w` | Hypothese |
| `dischargeAvailPower` | W | `sf_discharge_available_w` | Hypothese |
| `todayEnergy` | Wh | `sf_today_energy_kwh` | Hypothese |
| `remainOutTime` | Minuten angenommen. 59940 bedeutet keine Schätzung. | `sf_remaining_output_min` | Hypothese |
| `remainInputTime` | Minuten angenommen. 59940 bedeutet keine Schätzung. | `sf_remaining_input_min` | Hypothese |
| `packNum` | Anzahl der von der Cloud gemeldeten Batteriepacks. | `sf_pack_num` | Abgeleitet |
| `packState` | Code, Bedeutung nicht geklärt | `sf_pack_state` | Hypothese |
| `gridState` | Code, Bedeutung nicht geklärt | `sf_grid_state` | Hypothese |
| `faultLevel` | Code, Bedeutung nicht geklärt | `sf_fault_level` | Hypothese |
| `packDataList[0].totalVol` | Durch 100 geteilt, angezeigt als V | `sf_pack_voltage_v` | abgeleitet |
| `packDataList[0].maxVol` | Durch 100 geteilt, angezeigt als V je Zelle | `sf_cell_max_voltage_v` | abgeleitet |
| `packDataList[0].minVol` | Durch 100 geteilt, angezeigt als V je Zelle | `sf_cell_min_voltage_v` | abgeleitet |
| `packDataList[0].version` | Text | `sf_battery_firmware` | abgeleitet |
| `packDataList[n].socLevel` | Prozent | `sf_pack<n>_soc_percent` | abgeleitet |
| `packDataList[n].power` oder `batcur × totalVol / 100` | W | `sf_pack<n>_power_w` | abgeleitet |
| `packDataList[n].batcur` | Signierter 16-Bit-Rohwert geteilt durch 10, in A | `sf_pack<n>_current_a` | abgeleitet |
| `packDataList[n].state` | 0 Standby, 1 Laden, 2 Entladen | `sf_pack<n>_state` | abgeleitet |
| `packDataList[n].heatState` | 0 aus, 1 an | `sf_pack<n>_heat_state` | abgeleitet |

### HEMS-System (`hems/system/detail`)

| Feld | Rohe Einheit und Skalierung | Entitätsschlüssel | Status |
|---|---|---|---|
| `id` | System-ID zur Zuordnung des HEMS-Geräts | keine (nur Geräteidentifikator; keine Entität) | in der Live-Detailantwort verifiziert |
| `chargeLimit` | W | `hems_charge_limit_w` | verifiziert (live 1200 W; entspricht der App-Ablesung vom 2026-12-10) |
| `dischargeLimit` | W | `hems_discharge_limit_w` | verifiziert (live 800 W; entspricht der App-Ablesung vom 2026-12-10) |
| `currentLimit` | A | `hems_current_limit_a` | verifiziert (live 63 A; entspricht der App-Ablesung vom 2026-12-10) |

Die HEMS-Listenzusammenfassung enthält Nullwerte; die Integration liest diese Felder aus `hems/system/detail`. Nur diese drei Einstellungen werden als rein lesende Diagnosesensoren auf einem separaten HEMS-Gerät bereitgestellt; keine Identifikatoren, Tarif-, Standort- oder Schreibpfade werden exponiert.

Der SolarFlow-AC-Eingang ist bei Neuinstallationen standardmäßig aktiv; bestehende Registereinträge behalten ihre Einstellung. Die Messsteckdose zeigt in beiden Richtungen positive Werte; die eine Ladebeobachtung bestätigt keine weiteren Betriebsarten.

Die PV-Gesamtleistung ist bei Neuinstallationen standardmäßig aktiv; bestehende Registereinträge behalten ihre Einstellung. Die separate berechnete PV-Energie integriert PV1–PV4, nicht `solarInputPower`; der Tagesvergleich und Vergleiche von PV2 und PV4 bei Werten ungleich 0 stehen aus. Die frühere 11-W-Momentaufnahme bei PV1–PV4 mit 0 W bleibt ungeklärt.

Spannungen werden nur aus dem ersten Pack gelesen. Jedes andere numerische oder boolesche Feld der SolarFlow-Antwort steht in dieser Tabelle oder ist mit seiner Begründung in [entity-catalog.de.md](entity-catalog.de.md) aufgeführt. Ein Test erzwingt das für jedes neue Feld.

Seriennummern, Geräteschlüssel und Netzwerkadressen werden nie als Entitäten gespeichert.

## 6. MQTT-Broker

- **Verbindung.** Host aus `iotUrl`, Standard-Port 1883 für Klartext-TCP. Port 8883 ist optional verfügbar. Bei Aktivierung führt der Client einen Preflight für Positivliste, private RootCA, Leaf/Issuer und Signaturen aus und verlangt von Paho eine von der eingebetteten RootCA signierte Zertifikatskette. Da das Live-Zertifikat keinen öffentlichen DNS-SAN hat, wird der öffentliche Hostnamenabgleich nach dem separaten Preflight absichtlich deaktiviert.
- **Anmeldung.** Benutzername aus `iotUserName`. Passwort aus `iotPassword`, entschlüsselt wie in Abschnitt 4 beschrieben. Die Client-ID ist das Sitzungstoken. Das Token wird damit im Klartext mit der Verbindung übertragen. Ob der Broker es protokolliert, ist unbestätigt.
- **Keepalive und Wiederverbindung.** Keepalive 30 s. Nach einem Verbindungsverlust wartet paho zwischen 1 s und 300 s, bevor es erneut versucht.
- **Richtung.** Die Integration abonniert nur. Sie veröffentlicht nie.
- **Themen.** Sie werden aus dem Produktschlüssel und dem Gerätschlüssel jedes unterstützten Geräts der Geräte-Liste gebildet:
  - Smart Meter: `/<productKey>/<deviceKey>/properties/report`
  - SolarFlow: `/<productKey>/<deviceKey>/properties/energy`
- **Nutzlast.** Ein JSON-Objekt. Die Integration liest:
  - `properties`: ein Objekt mit den Werten. Smart Meter: `totalPower`, `totalActiveEnergy`. SolarFlow: Leistung, SOC, Limits, Restzeiten sowie PV-/Netz-/Haus-/Off-grid-Werte, wenn vorhanden.
  - `packData`: eine Liste mit Batterypack-Objekten. Der erste Pack liefert Temperatur, Gesamtspannung, maximale/minimale Zellspannung und Firmware in unterstützten Zuordnungen.
  - `circuits`: eine Liste von Objekten mit `phase` und `p` (nur Report des Smart Meters). Andere Einträge werden ignoriert.
  - Andere Schlüssel werden ignoriert, sofern kein unterstütztes Mapping vorhanden ist.
- **Fehler.** Eine Nachricht, die kein JSON oder kein JSON-Objekt ist, wird ignoriert.

## 7. Sitzungen

- Der Client meldet sich einmal je Sitzung an und nutzt das Sitzungstoken für alle Anfragen.
- Eine erneute Anmeldung erfolgt nur, wenn die Sitzung abgelehnt wird (HTTP oder Code 401). Der Coordinator wiederholt den Abruf nach einer neuen Anmeldung einmal. Wird auch das abgelehnt, gilt das gespeicherte Passwort als ungültig, und der Ablauf zur erneuten Anmeldung startet.
- **Beobachtet:** In Tests hat eine Anmeldung über die Integration die Zendure-App auf dem Telefon abgemeldet. Das spricht für eine aktive Sitzung je Konto. Nicht unabhängig geprüft. Die Cloud dokumentiert das nicht.
- Das Sitzungstoken bleibt im Speicher. Das Konto-Passwort wird im Konfigurationseintrag gespeichert; der öffentliche App-Schlüssel ist im Integrationscode enthalten. Bei Einträgen der Version 1 wird eine doppelte Schlüsselkopie entfernt, wenn sie dem eingebetteten Schlüssel entspricht; abweichende alte Schlüssel bleiben aus Kompatibilitätsgründen erhalten. [SECURITY.de.md](../SECURITY.de.md) beschreibt das Sicherheitsmodell.

## 8. Geteilter Zugang

- Eigene Geräte stammen aus der Geräte-Liste des Kontos.
- Geteilte Geräte stammen aus den Heimsystemen: der Systemliste (erste Seite) und, für jedes System, der Geräte-Liste seines Details. Geteilte Geräte werden über die Geräte-ID mit den eigenen zusammengeführt. Der erste Eintrag gewinnt, eigene Geräte kommen zuerst.
- **Maintainer-Test (im Repository nicht reproduzierbar):** Das Gastkonto und das Hauptkonto sehen dasselbe Heimsystem und dieselben Geräte-IDs.
- **Ausfall des geteilten Pfads:** Ein Authentifizierungsfehler auf dem geteilten Pfad wird als Ausfall dieses Pfads behandelt. Er löst keine Anmeldung aus. Details stehen in [ENGINEERING.de.md](ENGINEERING.de.md), Abschnitt 4.
- **Discovery-Fallback bei deaktiviertem HEMS (Live-Nachprüfung 2027-01-01 auf v2.1.0):** Wenn **Zum HEMS hinzufügen** in der Zendure-App deaktiviert ist, kann Zendure einen zuvor bekannten SolarFlow aus den Konto- oder Heimsystemlisten auslassen. Der Coordinator ergänzt die aktuelle Liste um unterstützte Geräte aus dem Home-Assistant-Geräteregister und ruft `device/solarFlow/detail` direkt über die Geräte-ID ab. Dies ist rein lesend, verwendet kein lokales Protokoll und keinen Schreib-Endpunkt und erhält bestehende Entitäten nur, solange der direkte Detailabruf funktioniert (allgemeine Haltegrenze 120 s). Im Readback vom 2027-01-01 blieben alle 55 Entitäten über mehr als 14 Stunden verfügbar; SolarFlow- und Zählerwerte aktualisierten sich, und `hems/system/detail` lieferte weiterhin die drei HEMS-Limitwerte. Der Schalterzustand je Gerät stammt aus der App-Angabe des Nutzers; der Readback beobachtet das Home-Assistant-Ergebnis. Siehe [HEMS_OFF_LIVE_VERIFICATION.de.md](HEMS_OFF_LIVE_VERIFICATION.de.md).

## 9. Grenzen und Verhalten

| Punkt | Wert |
|---|---|
| Abstand der Cloud-Abfrage | Standard 60 s, einstellbar von 10 s bis 300 s (`DEFAULT_POLL_INTERVAL_S`, `MIN_POLL_INTERVAL_S`, `MAX_POLL_INTERVAL_S`) |
| Anfragen je Abruf | Normal 2 + S + D. S ist die Anzahl der Heimsysteme auf der ersten Seite, D die Anzahl der unterstützten Geräte. Während der Pause des geteilten Pfads: 1 + D. |
| Timeout je Anfrage | 30 s |
| Gesamtzeit der Prüfung bei der Einrichtung | 65 s |
| Pause des geteilten Pfads nach einem Fehler | 600 s |
| Cache geteilter Geräte nach einem Fehler | Höchstens 3600 s |
| Halten der Werte eines fehlgeschlagenen Geräts | Höchstens 120 s |
| Altersgrenze der Live-MQTT-Werte | 120 s |
| Wartezeit der MQTT-Wiederverbindung | Zwischen 1 s und 300 s |

Der Abruf hat keinen eigenen Backoff. Nach einem fehlgeschlagenen Abruf folgt der nächste dem regulären Abstand. Die Anfragezahlen sind aus dem Code abgeleitet und nicht gemessen.

## 10. Bewusst nicht dokumentiert

- **Andere Endpunkte.** Die Integration ruft nur lesende Endpunkte auf. Endpunkte zum Ändern von Geräteeinstellungen oder für andere Aktionen sind nicht dokumentiert.
- **Kryptografische Details.** Die Signaturbildung und der Entschlüsselungsalgorithmus des Broker-Passworts sind nicht dokumentiert. Der eingebettete öffentliche Schlüssel ist oben beschrieben; private oder kontospezifische Schlüssel sind nicht enthalten.
- **Gerätesteuerung.** Das Steuern von Geräten gehört nicht zu dieser Integration und wird nicht beschrieben. Der D0 ist eine rein lesende Messquelle. SolarFlow-Schreibkandidaten und die HEMS-Arbitrierungsentscheidung stehen in [CONTROL_SCOPE.de.md](CONTROL_SCOPE.de.md).
- **Prüfung der Schreibpfade (statisch, 2027-01-01, v2.1.0).** `client/api.py` definiert sechs Endpunkt-Konstanten: die Anmeldung und fünf Lese-Endpunkte. Die HTTP-Methode `POST` ist der Transport signierter Anfragen und keine Schreiboperation. Die Integration registriert keine Dienste, stellt nur Sensor-Entitäten bereit und hat keine Gerätebefehls-, MQTT-Publish- oder Schreibmethode. Mögliche künftige Schreibkandidaten stehen in [CONTROL_SCOPE.de.md](CONTROL_SCOPE.de.md).

## Verwandte Dokumente

- [ENGINEERING.de.md](ENGINEERING.de.md): Architektur, Zeitverhalten, Fehlerbilder, Qualitätsprüfungen.
- [entity-catalog.de.md](entity-catalog.de.md): Status und Begründung je Feld sowie offene Punkte.
- [FINDINGS.de.md](FINDINGS.de.md): Beleg- und Messprotokoll zu den Daten.
