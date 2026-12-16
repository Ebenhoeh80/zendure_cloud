# Entitätenübersicht: SolarFlow 800 Pro2

> English primary version: [entity-catalog.md](entity-catalog.md) · Deutsche Fassung: this page · Version française: [entity-catalog.fr.md](entity-catalog.fr.md) · Versión en español: [entity-catalog.es.md](entity-catalog.es.md)

Diese Seite erklärt, welche Felder der Zendure-Cloud für den SolarFlow 800 Pro2 zu Entitäten werden und warum die übrigen nicht. Die maßgebliche Zuordnung steht in `custom_components/zendure_cloud/client/mapping.py`. Ein Test (`tests/test_mapping.py`, Klasse `FieldCoverageTest`) schlägt fehl, wenn ein neues Cloud-Feld auftaucht, das weder zugeordnet noch mit Begründung ausgelassen ist. Live-Werte vom MQTT-Broker stehen in einem eigenen Abschnitt weiter unten.

## Statuswerte

| Status | Bedeutung | Standardmäßig aktiv |
|---|---|---|
| `verified` | Mit dem Wert verglichen, den die Zendure-App anzeigt | ja |
| `derived` | Folgt aus dem Aufbau der Antwort oder aus einer konsistenten Messung | ja |
| `hypothesis` | Aus Feldnamen oder Beschriftungen plausibel, nicht geprüft | nein |

Entitätsnamen tragen keinen Status-Marker. Der Evidenzstatus bleibt im Attribut `evidence_status` sichtbar; Namen sind nur Anzeigenamen, Entitätsschlüssel und Unique IDs ändern sich nicht.

## PV-Eingänge

Die Cloud meldet vier PV-Eingänge (`pvNum` = 4) mit den Feldern `pvPower1` bis `pvPower4` und der Summe `solarInputPower`. Alle sind Entitäten. Am 2026-12-11 stimmten PV1 (`sf_pv1_power_w`) und PV3 (`sf_pv3_power_w`) bei einer Ablesung mit der Anzeige der App überein. Sie sind verifiziert und standardmäßig aktiv. PV2 (`sf_pv2_power_w`) und PV4 (`sf_pv4_power_w`) stimmten am 2026-12-11 bei 0 W mit der App überein; sie sind `derived` und standardmäßig aktiv, die Feldidentität ist bei noch nicht verglichenen Werten ungleich 0 aber offen. Die PV-Gesamtleistung `solarInputPower` (`sf_pv_power_w`) ist anhand eines ungefähr zeitgleichen Vergleichs am 2026-12-11 gegen 09:15 verifiziert: App 266 W, direkte Home-Assistant-Entität 270 W (Recorder um 09:15:10). Sie ist bei Neuinstallationen standardmäßig aktiv; bestehende Registereinträge behalten ihre Einstellung. Für die PV-Energie gesamt wird sie nicht verwendet; diese integriert PV1–PV4. Details: [FINDINGS.de.md](FINDINGS.de.md), Abschnitt 17.

## Akku

- Ladestand und Grenzen: `electricLevel`, `minSoc`, `socSet` (abgeleitet: passt zu Akkuspannung und Grenzen; noch nicht mit der App verglichen).
- Temperatur: `maxTemp` des Akku-Packs (`derived`: Einheit aus der lokalen Offset-Formel plausibel, nicht per App bestätigt).
- Spannung: `totalVol` des Packs in 0,01 V (abgeleitet; passt zu den Zellspannungen `maxVol` und `minVol`, die ebenfalls in 0,01 V vorliegen).
- Lade- und Entladeleistung: Fluss A (`outputPackPower`) ist die Ladeleistung, Fluss B (`packInputPower`) die Entladeleistung. Externe Projekte stimmen dieser Richtung zu; die Cloud-Dokumentation nennt die Felder ohne Richtung. Die App zeigte beim Laden 11 W, das passt zu Fluss A. Das eine gemessene Entladeereignis passte zu Fluss B (799 W mit Spannungseinbruch), aber der Ladestand stieg in derselben Minute und Fluss A zeigte dort 0 W. Die Entladerichtung ist also gestützt, aber **noch nicht vollständig bestätigt**.
- `sf_battery_power_w` ist Fluss A minus Fluss B: positiv beim Laden, negativ beim Entladen. Das ist das umgekehrte Vorzeichen des Akkuwerts in der Zendure-Home-Assistant-Integration.
- Per-Pack-Entitäten: Enthält `packDataList` einen Pack, erzeugt die Integration `sf_pack1_*`, `sf_pack2_*` usw. für Packs 1–8. Verfügbar sind SOC, Leistung, Strom, Zustand und Heizzustand. Pack-Seriennummern werden weder als Entity-ID noch als Name verwendet.
- Per-Pack-Messwerte: Für jeden gemeldeten Pack 1–8 mappt die Integration SOC, Leistung, Strom, Zustand und Heizzustand auf `sf_pack<n>_<soc_percent|power_w|current_a|state|heat_state>`. Pack-Seriennummern werden nie angezeigt.
- Firmware: die Versionszeichenkette `version` des Packs (abgeleitet).

## Ausgang, Netz und Grenzen

`outputHomePower` (`sf_home_power_w`, „Ausgang zum Haus“) ist anhand eines ungefähr zeitgleichen Vergleichs am 2026-12-11 gegen 09:15 verifiziert: App 202 W und direkte Home-Assistant-Entität 203 W. Es ist der Ausgang zum Haus, nicht Gesamtverbrauch oder Akkuleistung allein; die Richtung von Netzbezug und Einspeisung ist damit nicht bestätigt. Ein früheres Ereignis zeigte 799 W, passend zum MQTT-Ausgang. Die Off-Grid-Steckdose `gridOffPower` (Entität „Off-Grid-Steckdose“) ist `derived`: Das Gerät hat eine Off-Grid-Steckdose und eine tägliche App-Energieablesung existiert, aber es gibt keinen Leistungsvergleich. `gridOffPower2` ist am Gerät nicht vorhanden und wird nicht zugeordnet. `gridInputPower` (`sf_grid_input_w`) ist `derived`: Eine natürliche Ladephase am 2026-12-11 gegen 16:38:20 zeigte 1000 W gegenüber ca. 999,7 W an einer Messsteckdose. Es ist der SolarFlow-AC-Eingang, nicht Netzeinspeisung oder gesamter Hausnetzbezug; die Steckdose zeigt in beiden Richtungen positive Werte. Kein App-Vergleich und keine Bestätigung weiterer Betriebsarten. Bei Neuinstallationen standardmäßig aktiv; bestehende Registereinträge behalten ihre Einstellung. Die übrigen Ausgangsfelder (`acOutputPower`, `dcOutputPower`, `invOutputPower`) sowie die verfügbaren Leistungen (`chargeAvailPower`, `dischargeAvailPower`) sind Hypothesen. `outputLimit` und `inverseMaxPower` sind abgeleitet.

## Energie und Zeit

- `todayEnergy`: Energie des Tages in Wh (Hypothese, nicht verifiziert). Der Wert blieb bei einer 10-minütigen Entladung bei 0,57 Wh und passt nicht zur Tagesbilanz der App (239 Wh Eingang, 77 Wh Ausgang). Die Entität ist standardmäßig deaktiviert. Frühere Fassungen dieser Seite führten ihn als verifiziert; das war falsch.
- `remainOutTime`: verbleibende Ausgangszeit, Einheit Minuten angenommen (Hypothese). Der Wert 59940 (999 Stunden) ist ein Platzhalter für „keine Schätzung“ und wird als nicht verfügbar angezeigt.
- `remainInputTime`: verbleibende Eingangs-/Ladezeit, Einheit Minuten angenommen (Hypothese). Der Wert 59940 (999 Stunden) ist ein Platzhalter für „keine Schätzung“ und wird als nicht verfügbar angezeigt.
- `packNum`: Anzahl der von der Cloud gemeldeten Batteriepacks (abgeleitet; keine Pack-Seriennummern werden als Entitäten angezeigt).

- `sf_pack_charge_total_kwh` („Akku geladen gesamt (berechnet)“) und `sf_pack_discharge_total_kwh` („Akku entladen gesamt (berechnet)“): aus der Akku-Leistung zwischen zwei Abfragen integrierte Energie (Trapezregel). Lücken über 180 Sekunden werden nicht integriert. Abgeleitet; standardmäßig aktiv. Die Cloud liefert keinen Energiezähler für den Akku, deshalb sind das Schätzungen.
- `sf_pv_total_kwh` („PV-Energie gesamt (berechnet)“): Summe der vier PV-Kanäle (`sf_pv1_power_w` bis `sf_pv4_power_w`), über das Abfrageintervall integriert. `derived`; standardmäßig aktiviert; keine Diagnose-Entität. Offen: Vergleich mit den Tagessummen der App.

## Zustände und Fehler

`packState`, `gridState`, `faultLevel`: Zustandscodes, Bedeutung nicht gesichert (Hypothesen, Diagnose-Kategorie). Beobachtungen und Einstufungen: [FINDINGS.de.md](FINDINGS.de.md), Abschnitt 13.

## Live-Werte über MQTT

Der MQTT-Broker der Cloud sendet Live-Meldungen für den Smart Meter und den SolarFlow. Die Integration abonniert sie nur und veröffentlicht nie etwas. Die Zuordnung steht in `map_mqtt_report` und `map_mqtt_energy` in `mapping.py`.

| Meldung | Entität | Status | Standardmäßig aktiv |
|---|---|---|---|
| Smart-Meter-Report | `meter_power_w`, `meter_energy_total_kwh`, `meter_phase1_w` bis `meter_phase3_w` | wie die abgefragten Werte (`derived`) | ja. Keine neuen Entitäten. |
| SolarFlow-Properties/Energie | SOC, SOC-Grenzen, PV, Batterie-Lade-/Entladeleistung, AC-/Netzeingang, Haus-/Off-grid-Ausgang, Ausgangslimit und Restzeiten | nach Feld abgeleitet oder Hypothese | nur bestehende Entitäten |
| SolarFlow-Packdaten | Packtemperatur, Gesamtspannung, maximale/minimale Zellspannung und Firmware | abgeleitet | nur bestehende Entitäten, wenn ein Packpayload vorhanden ist |
| SolarFlow-HEMS | Binärsensor `sf_hems_active`; aktiv für 60 Sekunden nach einer `properties/energy`-MQTT-Meldung | abgeleitet | ja |
| SolarFlow-Energie | `sf_output_power_w` (MQTT-Feld `outputPower`) | Hypothese | nein |
| SolarFlow-Energie | `sf_charge_power_w` (MQTT-Feld `chargePower`) | Hypothese | nein |

- Die Smart-Meter-Entitäten sind dieselben Entitäten wie bei der Abfrage. Ein Live-Wert ersetzt den abgefragten Wert, solange er höchstens 120 Sekunden alt ist.
- Die beiden SolarFlow-Entitäten werden angelegt, sobald die erste Live-Meldung eintrifft, nicht bei der Einrichtung. Sie haben keinen abgefragten Wert. Nach 120 Sekunden ohne Live-Meldung zeigen sie „nicht verfügbar“.
- Die Richtung beider Werte ist **noch nicht bestätigt**.
- Die HTTP-Detailabfrage ordnet `outputPower` und `chargePower` nicht zu. Sie erscheinen nur hier, aus der MQTT-Energiemeldung.
- Zusätzliche Live-Felder werden nur als Überlagerung gemappt. Die HTTP-Abfrage bleibt die vollständige Quelle; MQTT erzeugt keine Werte für fehlende oder fehlerhafte Felder.
- Eine top-level `packData`-Liste wird aus der MQTT-Meldung übernommen. Der erste Pack liefert Temperatur, Gesamtspannung, maximale/minimale Zellspannung und Firmware, wenn ein erkanntes Feld vorhanden ist.
- `sf_hems_active` ist ein Binärsensor je unterstütztem SolarFlow-Gerät. Er ist an, wenn in den letzten 60 Sekunden ein `properties/energy`-MQTT-Heartbeat der Cloud eingetroffen ist. Nach 60 Sekunden ohne diesen Heartbeat ist er aus. Das ist ein aus dem MQTT-Heartbeat abgeleitetes HEMS-Aktivitätssignal, keine HEMS-Schreib- oder Steueroperation.

## Nicht zugeordnet, mit Begründung

| Gruppe | Felder (Beispiele) | Begründung |
|---|---|---|
| Zyklus-Mittelwerte | `solarInputPowerCycle`, `packInputPowerCycle`, `gridInputPowerCycle` | Mittelwerte; die Momentanwerte werden verwendet |
| Konfiguration | `smartMode`, `acMode`, `socLimit`, `panelNums`, `acCoupling` | Einstellungen, keine Messwerte |
| Kennungen und Metadaten | `productType`, `bindId`, `clusterId`, `version`, `isDeleted` | Kennungen oder Zähler |
| Zeitstempel | `createTime`, `updateTime` | Noch nicht genutzt |
| Doppelte Werte | Pack-`socLevel` (gleich wie `electricLevel`), Pack-`softVersion` (Firmware als Zahl, gleich wie die Zeichenkette `version`) | Gleiche Information |
| Unklar | `solarPower1`, `solarPower2`, `energyPower`, `outputInversePower`, `hyperTmp` | Bedeutung nicht gesichert; im Test null oder ohne Aussage |
| Am Gerät nicht vorhanden | `gridOffPower2` | Das Gerät hat nur eine Off-Grid-Steckdose; das Feld ist immer 0 |
| Textfelder | Namen, Seriennummern, Netzwerkdaten | Keine Messwerte; werden nie als Entitäten gespeichert |

`outputPower` und `chargePower` werden aus der HTTP-Detailabfrage nicht zugeordnet. Die MQTT-Energiemeldung mit denselben Feldnamen speist die beiden Live-Entitäten oben.

Seriennummern, Geräteschlüssel und Netzwerkadressen werden nie als Entitäten angezeigt.

## Entitäts-IDs, die nicht zum Namen passen

Einige Entitäts-IDs wurden mit einem früheren Namen angelegt und beim Korrigieren der Namen nicht geändert. Die Integration ordnet Werte über die eindeutige ID (Gerät und Feldschlüssel) zu, nicht über die Entitäts-ID. Die Entitäts-IDs bleiben unverändert, damit Automationen und Dashboards nicht brechen.

| Entitäts-ID endet auf | Aktueller Name | Schlüssel | Hinweis |
|---|---|---|---|
| `akku_ladeleistung` | Akku-Entladeleistung | `sf_pack_input_power_w` | Die ID sagt Laden; das Feld misst Entladen. |
| `akku_entladeleistung` | Akku-Ladeleistung | `sf_pack_output_power_w` | Die ID sagt Entladen; das Feld misst Laden. |
| `netzeinspeisung` | AC-Gesamteingangsleistung | `sf_grid_input_w` | Die ID legt Netzeinspeisung nahe; beobachtet wurde der SolarFlow-AC-Eingang, nicht Einspeisung oder gesamter Hausnetzbezug. |

Die Ursache ist die frühe Namensgebung. Umbenennungen haben nur die Anzeigenamen geändert (siehe [CHANGELOG.de.md](../CHANGELOG.de.md), 0.3.0b2 und 0.3.0b3).

## Abgleich mit der App

Am 2026-12-11 wurden die Werte der folgenden Entitäten mit der App verglichen (Eingang PC am 2026-12-10). Methode, Hinweise und offene Punkte stehen in [FINDINGS.de.md](FINDINGS.de.md), Abschnitt 17.

| Entität (Schlüssel) | Ablesezeit | App | Integration | Abweichung | Status |
|---|---|---|---|---|---|
| PV1-Leistung (`sf_pv1_power_w`) | 09:12 | 110 W | 111 W | +1 W | verified |
| PV3-Leistung (`sf_pv3_power_w`) | 09:12 | 125 W | 126 W | +1 W | verified |
| PV2-Leistung (`sf_pv2_power_w`) | 2026-12-11, Uhrzeit nicht angegeben | 0 W | 0 W | 0 W | derived |
| PV4-Leistung (`sf_pv4_power_w`) | 2026-12-11, Uhrzeit nicht angegeben | 0 W | 0 W | 0 W | derived |
| PV-Gesamtleistung (`sf_pv_power_w`) | gegen 09:15 | 266 W | 270 W (direkte Entität; Recorder 09:15:10) | +4 W | verified |
| Akku-Ladeleistung (`sf_pack_output_power_w`) | 09:15 | 64 W | 67 W | +3 W | verified |
| Ausgang zum Haus (`sf_home_power_w`) | gegen 09:15 | 202 W | 203 W (direkte HA-Entität) | +1 W | verified |
| Netzbezug heute (`meter_energy_today_kwh`) | 09:21 | 29,03 kWh | 29,03 kWh | 0 kWh | derived |
| Eingang PC, Energie des Tages (`sf_today_energy_kwh`) | 2026-12-10, 16:30 | 0,57 Wh | 0,57 Wh | 0 Wh | hypothesis |

## Offene Punkte

- PV2 und PV4 bei Werten ungleich 0: noch nicht verglichen. Weitere Vergleiche der PV-Gesamtleistung, Akkuleistung und Ausgangsfelder sind nötig. Die frühere Momentaufnahme mit 11 W in `solarInputPower` bei PV1–PV4 mit 0 W bleibt ungeklärt; die Übereinstimmung um 09:15 belegt keine Gleichheit mit den Kanälen. Tageswerte sind noch nicht verglichen (siehe [FINDINGS.de.md](FINDINGS.de.md), Abschnitt 17).
- Die Richtung der Live-Werte `sf_output_power_w` und `sf_charge_power_w` muss gegen die App geprüft werden.
- `sf_output_power_w`: Ein gemessenes Ereignis (800 W) deutet auf Ausgang ins Haus. Der Status bleibt vorerst `hypothesis`, weil die Umstellung auf `derived` die Entität auch standardmäßig aktivieren würde. Das ist eine eigene Entscheidung.
- Entladerichtung: bestätigen durch eine Entladung unter bekannter Last, bei gleichzeitiger Aufzeichnung des Ladestands.
- `todayEnergy`: die Tagesbilanz der App in Wh nachvollziehen.
- Die MQTT-Meldungen enthalten eventuell Felder, die noch nicht genutzt werden. Genutzt werden nur die oben aufgeführten Felder.
