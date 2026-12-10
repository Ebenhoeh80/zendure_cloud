# Entitätenübersicht: SolarFlow 800 Pro

> English primary version: [entity-catalog.md](entity-catalog.md)

Diese Seite erklärt, welche Felder der Zendure-Cloud für den SolarFlow 800 Pro zu Entitäten werden und warum die übrigen nicht. Die maßgebliche Zuordnung steht in `custom_components/zendure_cloud/client/mapping.py`. Ein Test (`tests/test_mapping.py`, Klasse `FieldCoverageTest`) schlägt fehl, wenn ein neues Cloud-Feld auftaucht, das weder zugeordnet noch mit Begründung ausgelassen ist. Live-Werte vom MQTT-Broker stehen in einem eigenen Abschnitt weiter unten.

## Statuswerte

| Status | Bedeutung | Standardmäßig aktiv |
|---|---|---|
| `verified` | Mit dem Wert verglichen, den die Zendure-App anzeigt | ja |
| `derived` | Folgt aus dem Aufbau der Antwort oder aus einer konsistenten Messung | ja |
| `hypothesis` | Aus Feldnamen oder Beschriftungen plausibel, nicht geprüft | nein (Diagnose-Kategorie) |

## PV-Eingänge

Die Cloud meldet vier PV-Eingänge (`pvNum` = 4) mit den Feldern `pvPower1` bis `pvPower4` und der Summe `solarInputPower`. Alle sind jetzt Entitäten. Ihre Werte waren im letzten Test null, deshalb ist die Zuordnung der Kanäle nicht geprüft.

## Akku

- Ladestand und Grenzen: `electricLevel`, `minSoc`, `socSet` (gegen die App geprüft).
- Temperatur: `maxTemp` des Akku-Packs (abgeleitet).
- Spannung: `totalVol` des Packs in 0,01 V (abgeleitet; passt zu den Zellspannungen `maxVol` und `minVol`, die ebenfalls in 0,01 V vorliegen).
- Lade- und Entladeleistung: Die Richtung der beiden Akkufelder ist **noch nicht bestätigt**. Die Entitäten heißen deshalb neutral (Fluss A = `outputPackPower`, Fluss B = `packInputPower`). Die Tagesansicht der App nennt Laden „Eingang“ und Entladen „Ausgang“, die Live-Ansicht und die Cloud-Werte stimmten aber nicht zu jedem geprüften Zeitpunkt überein.
- Firmware: die Versionszeichenkette `version` des Packs (abgeleitet).

## Ausgang, Netz und Grenzen

Ausgangs- und Netzfelder (`outputHomePower`, `gridInputPower`, `gridOffPower`, `gridOffPower2`, `acOutputPower`, `dcOutputPower`, `invOutputPower`) sowie die verfügbaren Leistungen (`chargeAvailPower`, `dischargeAvailPower`) sind Hypothesen. `outputLimit` und `inverseMaxPower` sind abgeleitet.

## Energie und Zeit

- `todayEnergy`: Energie des Tages in Wh, durch die Tagesansicht der App bestätigt (verifiziert).
- `remainOutTime`: verbleibende Ausgangszeit, Einheit Minuten angenommen (Hypothese). Der Wert 59940 (999 Stunden) ist ein Platzhalter für „keine Schätzung“ und wird als nicht verfügbar angezeigt.

## Zustände und Fehler

`packState`, `gridState`, `faultLevel`: Zustandscodes, Bedeutung nicht gesichert (Hypothesen, Diagnose-Kategorie).

## Live-Werte über MQTT

Der MQTT-Broker der Cloud sendet Live-Meldungen für den Smart Meter und den SolarFlow. Die Integration abonniert sie nur und veröffentlicht nie etwas. Die Zuordnung steht in `map_mqtt_report` und `map_mqtt_energy` in `mapping.py`.

| Meldung | Entität | Status | Standardmäßig aktiv |
|---|---|---|---|
| Smart-Meter-Report | `meter_power_w`, `meter_energy_total_kwh`, `meter_phase1_w` bis `meter_phase3_w` | wie die abgefragten Werte (`verified`, `derived`) | ja. Keine neuen Entitäten. |
| SolarFlow-Energie | `sf_output_power_w` (MQTT-Feld `outputPower`) | Hypothese | nein |
| SolarFlow-Energie | `sf_charge_power_w` (MQTT-Feld `chargePower`) | Hypothese | nein |

- Die Smart-Meter-Entitäten sind dieselben Entitäten wie bei der Abfrage. Ein Live-Wert ersetzt den abgefragten Wert, solange er höchstens 120 Sekunden alt ist.
- Die beiden SolarFlow-Entitäten werden angelegt, sobald die erste Live-Meldung eintrifft, nicht bei der Einrichtung. Sie haben keinen abgefragten Wert. Nach 120 Sekunden ohne Live-Meldung zeigen sie „nicht verfügbar“.
- Die Richtung beider Werte ist **noch nicht bestätigt**.
- Die HTTP-Detailabfrage ordnet `outputPower` und `chargePower` nicht zu. Sie erscheinen nur hier, aus der MQTT-Energiemeldung.

## Nicht zugeordnet, mit Begründung

| Gruppe | Felder (Beispiele) | Begründung |
|---|---|---|
| Zyklus-Mittelwerte | `solarInputPowerCycle`, `packInputPowerCycle`, `gridInputPowerCycle` | Mittelwerte; die Momentanwerte werden verwendet |
| Konfiguration | `smartMode`, `acMode`, `socLimit`, `panelNums`, `acCoupling` | Einstellungen, keine Messwerte |
| Kennungen und Metadaten | `productType`, `bindId`, `clusterId`, `version`, `isDeleted` | Kennungen oder Zähler |
| Zeitstempel | `createTime`, `updateTime` | Noch nicht genutzt |
| Doppelte Werte | Pack-`socLevel` (gleich wie `electricLevel`), Pack-`softVersion` (Firmware als Zahl, gleich wie die Zeichenkette `version`) | Gleiche Information |
| Unklar | `solarPower1`, `solarPower2`, `energyPower`, `outputInversePower`, `hyperTmp` | Bedeutung nicht gesichert; im Test null oder ohne Aussage |
| Textfelder | Namen, Seriennummern, Netzwerkdaten | Keine Messwerte; werden nie als Entitäten gespeichert |

`outputPower` und `chargePower` werden aus der HTTP-Detailabfrage nicht zugeordnet. Die MQTT-Energiemeldung mit denselben Feldnamen speist die beiden Live-Entitäten oben.

Seriennummern, Geräteschlüssel und Netzwerkadressen werden nie als Entitäten angezeigt.

## Offene Punkte

- Die Werte der PV-Eingänge, der Akkuleistung und der Ausgangsfelder müssen bei Tageslicht und während des Ladens und Entladens gegen die App geprüft werden.
- Die Richtung der Live-Werte `sf_output_power_w` und `sf_charge_power_w` muss gegen die App geprüft werden.
- Die MQTT-Meldungen enthalten eventuell Felder, die noch nicht genutzt werden. Genutzt werden nur die oben aufgeführten Felder.
