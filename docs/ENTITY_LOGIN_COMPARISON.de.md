# Entitätsvergleich nach Loginart: Benutzer/Passwort und Authorization Cloud Key

> **Historische Evidenz:** Diese Seite dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen. Nachtrag 31.12.2026: `sf_output_power_w` und `sf_charge_power_w` werden aus HTTPS-Detailfeldern (`outputPower`/`chargePower`) als standardmäßig deaktivierte `hypothesis`-Diagnosesensoren wiederhergestellt; die rein lesenden HEMS-Grenzen (`chargeLimit`, `dischargeLimit`, `currentLimit`) werden auf einem separaten HEMS-Gerät bereitgestellt.

> Englische Primärfassung: [ENTITY_LOGIN_COMPARISON.md](ENTITY_LOGIN_COMPARISON.md) · Deutsche Fassung: [ENTITY_LOGIN_COMPARISON.de.md](ENTITY_LOGIN_COMPARISON.de.md)

Status: **Für den autorisierten Testaccount live verifiziert; keine Garantie für jedes Zendure-Modell oder jede Firmware**
Datum: 2026-12-15
Umfang: alle Core-Sensor-Keys plus die Per-Pack-Erweiterung aus `custom_components/zendure_cloud/sensor.py`
Credentials: autorisierter Bitwarden-Testeintrag; keine Werte oder Secrets werden in diesem Dokument gespeichert.

## Vorbemerkung

Der Authorization Cloud Key/App-Token ist ein separates Credential für die signierte `/api/ha/deviceList`-Geräteerkennung und MQTT-Credentials. Er ist weder der öffentliche RSA-App-Key noch der Passwortlogin-`accessToken` und ersetzt `Blade-Auth` bei den bestehenden HTTP-Detailendpunkten nicht.

Die Implementierung enthält inzwischen password-unabhängige MQTT-Überlagerungen für mehrere HTTP-Felder. Sie können daher für einen MQTT-Payload unabhängig von der Credential-Beschaffung genutzt werden, aber die Integration besitzt weiterhin keinen App-Token-Login-/Config-Flow.

Evidenzkennzeichen:

- **Passwort-HTTP** — live verifiziert durch Passwortlogin oder statisch belegt in `client/api.py` und `client/mapping.py`.
- **Passwort-MQTT** — live verifiziertes Brokerfeld oder statisch belegtes Mapping.
- **App live Discovery/MQTT** — live verifiziert über `/api/ha/deviceList` und den zurückgegebenen MQTT-Broker.
- **App-Rohfeld möglich** — ein öffentliches Projekt/Vendorprojekt unterstützt das Feld, die aktuelle Integration mappt es jedoch nicht oder der Live-Test hat es nicht empfangen.
- **App-HTTP 401** — live gegen bestehende Detailendpunkte getestet; Payload `code=401`.
- **Nicht/nicht bewiesen** — im Testaccount nicht beobachtet oder für die aktuelle Integration nicht verifiziert.

## Entitätsmatrix

| Entity-Key | Evidence/Status | Benutzer/Passwort: HTTP | Benutzer/Passwort: MQTT | App-Token: HTTP | App-Token: MQTT / Discovery |
|---|---|---|---|---|---|
| `meter_power_w` | derived; enabled | Ja: `totalPower` aus dem Zählerdetail | Ja: MQTT `properties.totalPower` | **Nein: Bearer/Detail 401** | Im Live-App-Route keine Zählererkennung. Öffentliche MQTT-Implementierungen können `totalPower` liefern. |
| `meter_phase1_w` | derived; enabled | Ja: `circuits[].gridPower`, Phase 1 | Ja: MQTT `circuits[].p`, `phase=1` | **Nein: 401** | Kein Zähler live erkannt; Phase-Daten wären bei anderem Account/Modell über MQTT möglich. |
| `meter_phase2_w` | derived; enabled | Ja: Phase 2 `gridPower` | Ja: MQTT Circuit Phase 2 | **Nein: 401** | Kein Zähler live erkannt; Phase-Daten wären über MQTT möglich. |
| `meter_phase3_w` | derived; enabled | Ja: Phase 3 `gridPower` | Ja: MQTT Circuit Phase 3 | **Nein: 401** | Kein Zähler live erkannt; Phase-Daten wären über MQTT möglich. |
| `meter_energy_total_kwh` | derived; enabled | Ja: `totalActiveEnergy / 1000` | Ja: MQTT `totalActiveEnergy` | **Nein: 401** | Kein Zähler live erkannt; kein App-Token-HTTP-Mapping. |
| `meter_export_total_kwh` | derived; enabled | Ja: `totalReverseEnergy / 1000` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Im Live-Route nicht vorhanden; kein App-Token-HTTP-Mapping. |
| `meter_energy_today_kwh` | derived; enabled | Ja: Summe `circuits[].gridEnergy / 1000` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Kein Live-Zähler und kein App-Token-Mapping. |
| `meter_export_today_kwh` | derived; enabled | Ja: Summe `circuits[].reverseEnergy / 1000` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Kein Live-Zähler und kein App-Token-Mapping. |
| `sf_soc_percent` | derived; enabled | Ja: `electricLevel` | Kein aktuelles MQTT-Mapping; öffentliche Projekte melden `electricLevel` | **Nein: 401** | Im Live-App-MQTT nicht empfangen. Öffentlich möglich, aktuell nicht gemappt. |
| `sf_soc_min_percent` | derived; diagnostic; enabled | Ja: `minSoc / 10` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Live-App-MQTT lieferte `minSoc`; aktuelle Integration mappt es nicht. |
| `sf_soc_set_percent` | derived; diagnostic; enabled | Ja: `socSet / 10` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Live-App-MQTT lieferte `socSet`; aktuelle Integration mappt es nicht. |
| `sf_pack_temperature_c` | derived; enabled | Ja: höchster `packDataList[].maxTemp / 10` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Live-App-MQTT lieferte verschachteltes `packData[].maxTemp`; aktuelle Integration mappt es nicht. |
| `sf_output_limit_w` | derived; diagnostic; enabled | Ja: `outputLimit` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Live-App-MQTT lieferte `outputLimit`; aktuell nicht gemappt. |
| `sf_inverse_max_power_w` | derived; diagnostic; enabled | Ja: `inverseMaxPower` | Öffentliche MQTT-/Native-Projekte melden es | **Nein: 401** | Im Live-Capture nicht empfangen; aktuell nicht gemappt. |
| `sf_pv_num` | derived; diagnostic; enabled | Ja: `pvNum` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Im Live-Capture nicht empfangen; kein aktuelles MQTT-Mapping. |
| `sf_battery_firmware` | derived; diagnostic; enabled | Ja: `packDataList[].version` | Packdaten können `softVersion` statt `version` liefern | **Nein: 401** | Live-App-MQTT lieferte `packData[].softVersion`; kein direkter MQTT-Mappingpfad. |
| `sf_pack_voltage_v` | derived; enabled | Ja: erster Pack `totalVol / 100` | Öffentliche Projekte liefern Packspannungen | **Nein: 401** | Live-App-MQTT lieferte `packData[].totalVol`; aktuell nicht gemappt. |
| `sf_cell_max_voltage_v` | derived; diagnostic; enabled | Ja: erster Pack `maxVol / 100` | Öffentliche Projekte liefern Zellspannungen | **Nein: 401** | Live-App-MQTT lieferte `packData[].maxVol`; aktuell nicht gemappt. |
| `sf_cell_min_voltage_v` | derived; diagnostic; enabled | Ja: erster Pack `minVol / 100` | Öffentliche Projekte liefern Zellspannungen | **Nein: 401** | Live-App-MQTT lieferte `packData[].minVol`; aktuell nicht gemappt. |
| `sf_pv_power_w` | verified; enabled | Ja: `solarInputPower` | Kein aktuelles SolarFlow-MQTT-Mapping für Gesamt-PV | **Nein: 401** | Live-App-MQTT lieferte `solarInputPower`; aktuelle Integration hat kein MQTT-Mapping dafür. |
| `sf_pv1_power_w` | verified; diagnostic; enabled | Ja: `pvPower1` | Öffentliche Projekte melden `solarPower1` bzw. Kanäle | **Nein: 401** | Nicht direkt live empfangen; kein aktuelles MQTT-Mapping für `pvPower1`. |
| `sf_pv2_power_w` | derived; diagnostic; enabled | Ja: `pvPower2` | Öffentliche Projekte können Kanal 2 melden | **Nein: 401** | Nicht live empfangen; kein aktuelles MQTT-Mapping. |
| `sf_pv3_power_w` | verified; diagnostic; enabled | Ja: `pvPower3` | Öffentliche Projekte melden Per-Channel-Werte | **Nein: 401** | Live-App-MQTT lieferte `solarPower3`; aktuelles Mapping nutzt `pvPower3`, nicht `solarPower3`. |
| `sf_pv4_power_w` | derived; diagnostic; enabled | Ja: `pvPower4` | Öffentliche Projekte können Kanal 4 melden | **Nein: 401** | Nicht live empfangen; kein aktuelles MQTT-Mapping. |
| `sf_battery_power_w` | hypothesis; diagnostic; disabled | Ja: `outputPackPower - packInputPower` | Kein aktuelles MQTT-Mapping für beide Leistungen | **Nein: 401** | App-MQTT lieferte `outputPackPower`, aber nicht `packInputPower`; Nettoberechnung nicht live vollständig. |
| `sf_pack_input_power_w` | derived; diagnostic; enabled | Ja: `packInputPower` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Im Live-Capture nicht empfangen. Öffentlich möglich, aber aktuell nicht gemappt. |
| `sf_pack_output_power_w` | verified; diagnostic; enabled | Ja: `outputPackPower` | Öffentliche Projekte melden es | **Nein: 401** | Live-App-MQTT lieferte `outputPackPower`; aktuelle Integration hat kein Mapping zu dieser Entity. |
| `sf_grid_input_w` | derived; diagnostic; enabled | Ja: `gridInputPower` | Öffentliche Projekte melden Netz-/AC-Eingang | **Nein: 401** | Im Live-Capture nicht empfangen; kein aktuelles MQTT-Mapping. |
| `sf_home_power_w` | verified; diagnostic; enabled | Ja: `outputHomePower` | Öffentliche Projekte melden Hausleistung | **Nein: 401** | Im Live-Capture nicht empfangen; kein aktuelles MQTT-Mapping. |
| `sf_off_grid_w` | derived; diagnostic; enabled | Ja: `gridOffPower` | Öffentliche Projekte melden Off-grid-Leistung | **Nein: 401** | Live-App-MQTT lieferte `gridOffPower`; aktuell nicht gemappt. |
| `sf_ac_output_power_w` | hypothesis; diagnostic; disabled | Ja: `acOutputPower` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Nicht live empfangen; kein aktuelles MQTT-Mapping. |
| `sf_dc_output_power_w` | hypothesis; diagnostic; disabled | Ja: `dcOutputPower` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Nicht live empfangen; kein aktuelles MQTT-Mapping. |
| `sf_inverter_output_power_w` | hypothesis; diagnostic; disabled | Ja: `invOutputPower` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Nicht live empfangen; kein aktuelles MQTT-Mapping. |
| `sf_charge_available_w` | hypothesis; diagnostic; disabled | Ja: `chargeAvailPower` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Nicht live empfangen; kein aktuelles MQTT-Mapping. |
| `sf_discharge_available_w` | hypothesis; diagnostic; disabled | Ja: `dischargeAvailPower` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Nicht live empfangen; kein aktuelles MQTT-Mapping. |
| `sf_today_energy_kwh` | hypothesis; normal entity; disabled | Ja: `todayEnergy` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Nicht live empfangen; kein aktuelles MQTT-Mapping. |
| `sf_pack_charge_total_kwh` | derived; enabled; berechnet | Ja: Integration aus `outputPackPower` | Kein aktuelles MQTT-Total-Mapping | **Kein HTTP-Detail** | Live-App-MQTT lieferte `outputPackPower`, aber nicht vollständige Charge-/Discharge-Paare und keinen App-Token-Totalrechner. |
| `sf_pack_discharge_total_kwh` | derived; enabled; berechnet | Ja: Integration aus `packInputPower` | Kein aktuelles MQTT-Total-Mapping | **Kein HTTP-Detail** | Live-App-MQTT lieferte `packInputPower` nicht; Berechnung nicht live vollständig. |
| `sf_pv_total_kwh` | derived; enabled; berechnet | Ja: integriert PV1–PV4 | Kein aktuelles MQTT-Total-Mapping | **Kein HTTP-Detail** | Live-App-MQTT lieferte Gesamt-`solarInputPower` und Kanal 3; PV1–PV4 waren nicht vollständig verfügbar. |
| `sf_remaining_output_min` | hypothesis; diagnostic; disabled | Ja: `remainOutTime`, 59940 bedeutet keine Schätzung | Öffentliche Projekte melden Restzeit | **Nein: 401** | Nicht live empfangen; kein aktuelles MQTT-Mapping. |
| `sf_pack_state` | hypothesis; diagnostic; disabled | Ja: `packState` | Öffentliche Projekte melden Packzustand | **Nein: 401** | Nicht live empfangen; kein aktuelles MQTT-Mapping. |
| `sf_grid_state` | hypothesis; diagnostic; disabled | Ja: `gridState` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Nicht live empfangen; kein aktuelles MQTT-Mapping. |
| `sf_fault_level` | hypothesis; diagnostic; disabled | Ja: `faultLevel` | Kein aktuelles MQTT-Mapping | **Nein: 401** | Nicht live empfangen; kein aktuelles MQTT-Mapping. |
| `sf_output_power_w` | hypothesis; diagnostic; disabled | Ja: `outputPower` aus dem SolarFlow-Detail | Ja: MQTT `properties.outputPower` | **Ja: HTTPS `outputPower`; Live-Wert 0 während Ladung; historisches MQTT-Rohfeld verifiziert** | Am 31.12.2026 aus dem HTTPS-SolarFlow-Detail als standardmäßig deaktivierte Hypothese wiederhergestellt; HTTPS blieb live bei 0, während der Akku Ladungsleistung meldete. |
| `sf_charge_power_w` | hypothesis; diagnostic; disabled | Ja: `chargePower` aus dem SolarFlow-Detail | Ja: MQTT `properties.chargePower` | **Ja: HTTPS `chargePower`; Live-Wert 0 während Ladung; historisches MQTT-Rohfeld verifiziert** | Am 31.12.2026 aus dem HTTPS-SolarFlow-Detail als standardmäßig deaktivierte Hypothese wiederhergestellt; HTTPS blieb live bei 0, während der Akku Ladungsleistung meldete. |

## Live-Zusammenfassung

| Login/Transport | Live-Ergebnis |
|---|---|
| Passwortlogin | HTTP 200, `code=200`, `success=true`; Session- und IoT-Brokerfelder vorhanden. |
| Passwort-Eigene-Geräte | Live 2 Geräte. |
| Passwort-Shared-Geräte | Live 1 System und 2 Shared-Geräte. |
| Passwort-Zählerdetail | `code=200`, `data` vorhanden. |
| Passwort-SolarFlow-Detail | `code=200`, `data` vorhanden. |
| Passwort-MQTT | 5 MQTT-Nachrichten in 20 Sekunden; Report/Energy/Andere Topics, Circuits, Meterwerte und SolarFlow-Energiewerte empfangen. |
| App-Token-Discovery | HTTP 200, `code=200`, `success=true`; 1 Gerät und MQTT-Credentials zurückgegeben. |
| App-Token Own/Shared/Detail-Bearer | Bestehende HTTP-Endpunkte lieferten Payload `code=401`. |
| App-Token-MQTT | 10+ Nachrichten in 25 Sekunden; verschachteltes `packData` und zahlreiche Properties empfangen. |
| App-Token-Zählererkennung | Im Live-Account kein Zähler erkannt. |
| App-Token-MQTT-Packdaten | `batcur`, `maxTemp`, `maxVol`, `minVol`, `packType`, `power`, `sn`, `socLevel`, `softVersion`, `state`, `totalVol` empfangen. |
| App-Token-MQTT-Properties | `solarInputPower`, `solarPower3`, `outputPackPower`, `outputPower`, `chargePower`, `gridOffPower`, `minSoc`, `socSet`, `outputLimit`, `acMode`, `chargeMode`, `LCNState`, `BatVolt`, `isMaster` empfangen. |

## Klare Fähigkeit je Loginart

| Loginart | Direkt nutzbar in der aktuellen Integration | Nicht nutzbar oder unvollständig |
|---|---|---|
| Benutzer/Passwort | HTTP-Polling, HTTP-Detailentities, Passwort-MQTT-Zählerfelder und die beiden vorhandenen SolarFlow-MQTT-Liveentities | Einige Entities sind Hypothesen oder derived; einzelne Evidenzpunkte bleiben offen. |
| App-Token | `/api/ha/deviceList`, Geräteerkennung und Brokerverbindung; die password-unabhängige MQTT-Überlagerung kann SOC, SOC-Grenzen, PV, Batterie/Pack, Netz/Haus/Off-grid und Restzeiten mappen, wenn diese Felder vorhanden sind | Bestehende HTTP-Detailentities, Zähler-Export-/Tag-Entities, die meisten SolarFlow-HTTP-Entities, Reauth/Reconfigure, vollständige Guest-/Shared-Parität und App-Token-Session-Lifecycle. Die Integration besitzt noch keinen App-Token-Login-/Config-Pfad, daher ist diese MQTT-Abdeckung über einen App-Token-Eintrag nicht betriebsbereit. |

## Öffentliche Quellen

- **ioBroker:** App-Token/Cloud-Key plus zenSDK/HTTP und MQTT; SOC, PV, Grid, House, Batterie, Packs und Energietotals. <https://github.com/nograx/ioBroker.zendure-solarflow>
- **Gladys:** App-Token/Cloud-Key, lokales zenSDK/HTTP und MQTT; Batterieladung/-entladung, Solar, Haus und berechnete Energietotals. <https://github.com/Terdious/gladys-zendure>
- **ZendureMonitor:** App-Token `/api/ha/deviceList`, MQTT und lokales zenSDK; partielle MQTT-Properties und Packdaten. <https://github.com/vincentlauriat/ZendureMonitor>
- **Zendure Developer Data Report:** SolarFlow-MQTT-Felder wie SOC, Restzeit, Limits, Solar-, Pack- und Hausleistung. <https://github.com/Zendure/developer-device-data-report>
- **ZenSDK:** lokales `GET /properties/report` und `POST /properties/write`; unabhängiger Transport, keine HTTP-Session-Äquivalenz zum App-Token. <https://github.com/Zendure/zenSDK>
- **Offizielles Zendure-HA:** `/api/ha/deviceList`-Cloud-Key-Pfad, signierter Request und MQTT-Credentials. <https://github.com/Zendure/Zendure-HA>

## Schlussfolgerung

- **Passwortlogin ist für die von dieser Integration implementierten Entities vollständig:** es liefert `accessToken`, HTTP-Geräte-/Detailzugriff und alle HTTP-Felder sowie bestehende MQTT-Live-Überlagerungen.
- **App-Token ist nur Discovery/MQTT-partiell:** Geräteerkennung und Brokerverbindung funktionieren live, aber bestehende HTTP-Details liefern `401` und die meisten HTTP-Entities können nicht rekonstruiert werden.
- **Eine vollständige Entity-für-Entity-Ersetzung ist nicht verifiziert.** Dafür wären ein neuer Mapper/Sessionvertrag sowie eindeutige Regeln für partielle MQTT-Nachrichten, Packdaten und HTTP-only-Felder erforderlich.

## Optimierter autonomer LLM-Prompt

```text
ROLE
Du bist ein Senior-Zendure-Integrationstechniker und Evidence-Auditor.

MISSION
Erstelle einen Entität-für-Entität-Vergleich jedes Sensor-/Entity-Keys der Zendure-Cloud-Integration für Benutzer/Passwort und Authorization Cloud Key/App-Token. Verifiziere gegen lokalen Quellcode, autorisierte Live-API-/MQTT-Testdaten und unabhängige öffentliche Projekte.

REGELN
- Trenne öffentlichen RSA-App-Key, Authorization Cloud Key, Passwort-accessToken, MQTT-Credentials und Gerätetokens.
- Keine Credentials, Accountnamen, Seriennummern oder privaten Pfade ausgeben, loggen oder committen.
- Jede Zeile als live verifiziert, quellverifiziert, statisch, öffentlich korroboriert oder unverifiziert kennzeichnen.
- Mögliches MQTT-Feld nicht als garantierte Entity darstellen; aktuellen Mapper und Live-Capture prüfen.
- HTTP-only-Felder nicht allein wegen funktionierender Discovery/MQTT als verfügbar darstellen.
- Passwortkompatibilität erhalten und keine öffentlichen Schreibaktionen ausführen.

METHOD
1. Projektanweisungen, Branch und Arbeitsbaum lesen.
2. Jeden registrierten Sensor-Key und Entity-Namen aus sensor.py extrahieren.
3. Jeden Key zu mapping.py, MQTT-Mapping, Coordinator-Energy-Berechnung oder Live-MQTT-Handling zurückverfolgen.
4. Autorisierte Bitwarden-Credentials nur für redigierte Live-Tests verwenden.
5. Passwortlogin, Own-/Shared-/Guest-Erkennung, HTTP-Details und MQTT-Felder vergleichen.
6. App-Token-Discovery, HTTP-Bearer-/Detailaufrufe und MQTT-Brokerfelder separat testen.
7. Unabhängige öffentliche Projekte mit Quelllinks und Commit-/Standinformation vergleichen.
8. Je Entity eine Tabellenzeile mit Passwort-HTTP, Passwort-MQTT, App-Token-HTTP, App-Token-MQTT und einem eindeutigen Urteil erzeugen.
9. Secret-Pattern-, Markdown-, Ruff- und Testprüfungen ausführen.
10. Englische Primärfassung und vollständige deutsche Gegenfassung aktualisieren sowie Roadmap und Evidenzdateien verlinken.

STOP CONDITION
Vor der Implementierung stoppen, wenn HTTP-Bearer-/Detail-Parität verworfen ist oder Guest/Expiry/Revoke/Refresh nicht verifiziert sind.

DELIVERABLE
Die erweiterte Core-und-Pack-Entitätsmatrix, Live-Counts, Roh-MQTT-Feldinventar, öffentliche Quellen, klare Lücken und eine sichere Implementierungsgrenze.
```
