# Entitätenübersicht: SolarFlow 800 Pro

> English primary version: [entity-catalog.md](entity-catalog.md)

Diese Seite erklärt, welche Felder der Zendure-Cloud für den SolarFlow 800 Pro zu Entitäten werden und warum die übrigen nicht. Die maßgebliche Zuordnung steht in `custom_components/zendure_cloud/client/mapping.py`. Ein Test (`tests/test_mapping.py`, Klasse `FieldCoverageTest`) schlägt fehl, wenn ein neues Cloud-Feld auftaucht, das weder zugeordnet noch mit Begründung ausgelassen ist.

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

## Nicht zugeordnet, mit Begründung

| Gruppe | Felder (Beispiele) | Begründung |
|---|---|---|
| Zyklus-Mittelwerte | `solarInputPowerCycle`, `packInputPowerCycle`, `gridInputPowerCycle` | Mittelwerte; die Momentanwerte werden verwendet |
| Konfiguration | `smartMode`, `acMode`, `socLimit`, `panelNums`, `acCoupling` | Einstellungen, keine Messwerte |
| Kennungen und Metadaten | `productType`, `bindId`, `clusterId`, `version`, `isDeleted` | Kennungen oder Zähler |
| Zeitstempel | `createTime`, `updateTime` | Noch nicht genutzt |
| Doppelte Werte | Pack-`socLevel` (gleich wie `electricLevel`), Pack-`softVersion` (Firmware als Zahl, gleich wie die Zeichenkette `version`) | Gleiche Information |
| Unklar | `solarPower1`, `solarPower2`, `energyPower`, `outputPower`, `chargePower`, `outputInversePower`, `hyperTmp` | Bedeutung nicht gesichert; im Test null oder ohne Aussage |
| Textfelder | Namen, Seriennummern, Netzwerkdaten | Keine Messwerte; werden nie als Entitäten gespeichert |

Seriennummern, Geräteschlüssel und Netzwerkadressen werden nie als Entitäten angezeigt.

## Offene Punkte

- Die Werte der PV-Eingänge, der Akkuleistung und der Ausgangsfelder müssen bei Tageslicht und während des Ladens und Entladens gegen die App geprüft werden.
- Die Live-Meldung über MQTT enthält eventuell weitere Felder, die die HTTP-Detailabfrage nicht liefert. Sie wird noch nicht genutzt.
