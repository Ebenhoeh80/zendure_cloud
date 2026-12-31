# Erkenntnisse: was die Zendure-Cloud-Daten zeigen

> **Historische Evidenz:** Diese Seite dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen. Nachtrag 31.12.2026: `sf_output_power_w` und `sf_charge_power_w` werden aus HTTPS-Detailfeldern (`outputPower`/`chargePower`) als standardmäßig deaktivierte `hypothesis`-Diagnosesensoren wiederhergestellt; die rein lesenden HEMS-Grenzen (`chargeLimit`, `dischargeLimit`, `currentLimit`) werden auf einem separaten HEMS-Gerät bereitgestellt.

> English primary version: [FINDINGS.md](FINDINGS.md) · Deutsche Fassung: this page · Version française: [FINDINGS.fr.md](FINDINGS.fr.md) · Versión en español: [FINDINGS.es.md](FINDINGS.es.md)

Stand: 2026-12-11. Messungen stammen vom 2026-12-10, sofern kein anderes Datum angegeben ist. Sie stammen aus einer Anlage: einem SolarFlow 800 Pro2 und einem Smart Meter D0. Verwandt: [ENGINEERING.de.md](ENGINEERING.de.md), [API.de.md](API.de.md), [entity-catalog.de.md](entity-catalog.de.md), [CHANGELOG.de.md](../CHANGELOG.de.md).

Diese Seite hält fest, was die Daten der Zendure-Cloud in der Integration zeigen, woher wir das wissen und was noch offen ist. Jedes Feld hat denselben Status wie in der Integration (`evidence_status`). Abschnitt 3 erklärt die Status.

> **Warnung.** Nichts auf dieser Seite ist kalibriert. Verwende keine `hypothesis`-Werte in Automationen.

## 1. Zusammenfassung

| Bereich | Stufe | Beleg in Kurzform |
|---|---|---|
| Laden des Akkus (`outputPackPower`) | Sicher (`verified`) | Eine Ablesung in der App: 11 W beim Laden. Neun andere Projekte stimmen zur Richtung überein. |
| Entladen des Akkus (`packInputPower`) | Wahrscheinlich (`derived`) | Sieben andere Projekte stimmen zur Richtung überein. Ein gemessenes Ereignis mit 799 W. Kein Abgleich mit der App. |
| Netto-Akkuleistung (Summe) | Offen (`hypothesis`) | Vorzeichenkonvention nicht bestätigt. |
| Ladestand, Untergrenze und Ziel | Wahrscheinlich (`derived`) | Skala 0,1 % passt zu den Daten. Kein Abgleich mit der App dokumentiert. |
| Akku-Spannung (`totalVol`) | Wahrscheinlich (`derived`) | Skala 0,01 V. Passt zu den Zellwerten und zum Spannungseinbruch beim Entladeereignis. |
| Ausgang zum Haus (`outputHomePower`) | Sicher (`verified`) | Ein ungefähr zeitgleicher Vergleich am 2026-12-11 gegen 09:15: App 202 W, direkte HA-Entität 203 W. Nicht Gesamtverbrauch oder Akkuleistung allein. |
| Zählerintegral Smart Meter | Wahrscheinlich (`derived`) | Integral über etwa 10 Minuten liegt innerhalb -5 % des Energiezählers. |
| Anzahl PV-Eingänge (`pvNum`) | Wahrscheinlich (`derived`) | In allen Ablesungen konstant 4. Keine andere Quelle nennt den Schlüssel. |
| PV1- und PV3-Leistung | Sicher (`verified`) | Ein App-Vergleich am 2026-12-11 um 09:12 (110 zu 111 W; 125 zu 126 W). Abschnitt 17. |
| PV2- und PV4-Leistung | Wahrscheinlich (`derived`), nur bei 0 W | Eine Ablesung der App am 2026-12-11 (Uhrzeit nicht angegeben) zeigte 0 W, die Integration 0 W. Noch nicht bei einem Wert ungleich 0 verglichen. Abschnitt 17. |
| PV-Gesamtleistung (`solarInputPower`) | Sicher (`verified`) | Ein ungefähr zeitgleicher Vergleich: App 266 W, direkte HA-Entität 270 W am 2026-12-11 gegen 09:15; Recorder 09:15:10. Abschnitt 17. |
| Akku-Temperatur (`pack.maxTemp`) | Wahrscheinlich (`derived`) | Einheit aus der lokalen Offset-Formel plausibel. Nicht per App bestätigt. |
| Energie heute (`todayEnergy`) | Offen (`hypothesis`) | Stimmt mit einem App-Wert überein. Bei einer Entladung konstant. App-Tagesbilanz nicht reproduziert. |
| Verbleibende Ausgangszeit (`remainOutTime`) | Offen (`hypothesis`) | Einheit (Minuten) nur aus anderen Projekten. |
| SolarFlow-AC-Eingang (`gridInputPower`) | Wahrscheinlich (`derived`) | Eine Ladephase am 2026-12-11 gegen 16:38:20: 1000 W gegenüber ca. 999,7 W an der Messsteckdose. Kein App-Vergleich; weitere Betriebsarten bleiben offen. |
| AC/DC-Ausgänge | Offen (`hypothesis`) | In den früheren Ablesungen null. |
| Off-Grid-Steckdose (`gridOffPower`) | Wahrscheinlich (`derived`) | Das Gerät hat eine Off-Grid-Steckdose und eine App-Tagessumme von 179,51 Wh am 2026-12-10. Kein Leistungsvergleich durchgeführt. Siehe Abschnitt 7. |
| Grenzen und Tarif (4 Einstellungen) | Sicher (`verified`) | Gleiche Werte in App und Cloud am 2026-12-10. |
| Exportschalter „Aus“ | Wahrscheinlich (`derived`) | Die Cloud-Werte passen zu „Aus“. Der Schalter wurde nicht getestet. |
| Modellname | Wahrscheinlich (`derived`) | Aus dem Gerätenamen übernommen. Die Antwort enthält kein Modellfeld. |
| Zustandscodes (`packState`) | Offen (`hypothesis`) | Code 2 entspricht in den Beobachtungen der Entladung. Code 1 kommt auch im Ruhezustand vor. Code 0 nicht beobachtet. Siehe Abschnitt 13. |
| Abfrage-Intervalle 10, 30 und 60 s | Gemessen | Alle Antworten HTTP 200. Keine Drosselung gesehen. Frische der Werte nicht belegt. Siehe Abschnitt 14. |
| Akku-Energiesummen (berechnet) | Wahrscheinlich (`derived`) | Aus der Akku-Leistung zwischen den Abfragen integriert. Schätzung mit Abtastfehler. Siehe Abschnitt 15. |

## 2. Methode

### Quellen

| Quelle | Verwendet für |
|---|---|
| Cloud-HTTP, nur lesend | Gerätedetails, eine Anfrage pro Minute (wie die Integration) |
| Cloud-MQTT, nur lesend | Live-Energiemeldungen des SolarFlow und Live-Zählermeldungen. Die Integration abonniert nur. |
| Öffentliche Projekte und Dokumente | Feldnamen, Einheiten, Skalierung und Vorzeichenkonventionen (Liste unten) |
| App-Ablesungen des Kontoinhabers | Tagesbilanz und Einstellungen, von Hand notiert mit Datum und ungefährer Uhrzeit |
| Statische Analyse der Zendure-App | Nicht als Beleg in diesem Dokument verwendet |

Öffentliche Projekte und Dokumente:

| Projekt | Verwendet für |
|---|---|
| [Zendure/developer-device-data-report](https://github.com/Zendure/developer-device-data-report) | Offizielle Cloud-MQTT-Dokumentation: Feldnamen und Einheiten |
| [Zendure/Zendure-HA](https://github.com/Zendure/Zendure-HA) | Offizielle Home-Assistant-Integration: Feldzuordnung und Vorzeichen des Nettowerts |
| [PHPGangsta/zendure-exporter](https://github.com/PHPGangsta/zendure-exporter) | Eigenschaftsliste (Kopie eines Herstellerdokuments vom 2026-01-04) und Metrikbeschreibung |
| [epicRE/zendure_ble](https://github.com/epicRE/zendure_ble) | Protokolldokumentation: Bedeutung und Skalierung der Felder |
| [Gielz1986/Zendure-HA-zenSDK](https://github.com/Gielz1986/Zendure-HA-zenSDK) | Home-Assistant-Paket: Skalierung der Felder |
| [nograx/ioBroker.zendure-solarflow](https://github.com/nograx/ioBroker.zendure-solarflow) | ioBroker-Adapter: Feldnamen, Skalierung und Steuerwerte |
| [arselzer/solarflow-homeassistant](https://github.com/arselzer/solarflow-homeassistant) | Home-Assistant-Konfiguration für den 800 Pro: Bedeutung der Felder. Eine Behauptung wird in Abschnitt 11 behandelt. |
| [JVmaisGpeur/ha-zendure-solarflow-local](https://github.com/JVmaisGpeur/ha-zendure-solarflow-local) | Home-Assistant-Sensoren: Bedeutung und Skalierung der Felder |
| [Schwippser/Solarflow-mqtt-HA](https://github.com/Schwippser/Solarflow-mqtt-HA) | MQTT-Konfiguration: Feldnamen und Skalierung |
| [windsurf/hassio-zendure-restapi](https://github.com/windsurf/hassio-zendure-restapi) | REST-Integration: Feldnamen |
| [Utini2000/Zendure-Solarflow-Local-HomeAssistant](https://github.com/Utini2000/Zendure-Solarflow-Local-HomeAssistant) | Changelog und Konfiguration für den 800 Pro |
| [reinhard-brandstaedter/solarflow](https://github.com/reinhard-brandstaedter/solarflow) | Steuerskript: Bedeutung der Akkufelder |
| [frankherchet/zendure-mqtt-hacs-integration](https://github.com/frankherchet/zendure-mqtt-hacs-integration) | MQTT-Integration: Feldnamen |
| [jknofe/zendure-mqtt-viewer](https://github.com/jknofe/zendure-mqtt-viewer) | MQTT-Anzeige: Bedeutung der Felder |

Mehrere dieser Quellen beschreiben dieselben Feldnamen für andere Produkte oder Firmware-Stände. Ihre Bedeutung wird auf den Cloud-Feldnamen übertragen. Diese Übertragung ist ein Risiko. Abschnitt 11 zeigt, wo sie nicht passt.

### Grenzen

- Die Messungen stammen aus einer Anlage und überwiegend von einem Tag im Dezember.
- Alle Messungen sind nur lesend. Es wurde nichts geschrieben oder gesteuert.
- In den früheren Messfenstern wurde kein Laden beobachtet, weder aus PV-Überschuss noch aus dem Netz. Eine spätere natürliche Ladephase stützt die Deutung des AC-Eingangs (Abschnitt 7); die Laderichtung stützt sich auch auf einen App-Wert.
- Im Messfenster gab es keine Sonne, deshalb waren alle PV-Werte null.
- Es gab ein Entladeereignis: rund 27 Sekunden Ausgang mit 800 W.
- App-Ablesungen wurden von Hand gemacht. Die Uhrzeiten sind ungefähr.

## 3. Bedeutung der Status

| Status | Bedeutung | Standardmäßig aktiv |
|---|---|---|
| `verified` | Mit dem Wert verglichen, den die App zeigt, oder mehrere unabhängige Messungen stimmen überein. | ja |
| `derived` | Folgt aus dem Aufbau der Daten oder aus einer konsistenten Rechnung. Kein direkter Abgleich mit der App. | ja |
| `hypothesis` | Nicht geprüft, oder die Belege widersprechen. | nein |

Eine Aussage ohne Quelle in diesem Dokument ist als **unverified** markiert.

## 4. Akkuflüsse

Zwei Cloud-Felder beschreiben den Leistungsfluss zwischen Gerät und Akku. Hier heißen sie Fluss A (`outputPackPower`) und Fluss B (`packInputPower`). Die offizielle Cloud-Dokumentation nennt sie „output to pack power“ und „pack input power“. Wörtlich gelesen ist Fluss A die Leistung in den Akku (Laden) und Fluss B die Leistung aus dem Akku (Entladen). Die Dokumentation nennt die Richtung nicht ausdrücklich.

| Größe | Feld | Status | Beleg |
|---|---|---|---|
| Ladeleistung | `outputPackPower` (Fluss A) | verified | Eine App-Ablesung: 11 W beim Laden (Uhrzeit nicht notiert). Eine Momentaufnahme am 2026-12-10 gegen 12:07 zeigte ebenfalls 11 W in diesem Feld. Neun andere Projekte stimmen zur Richtung überein. |
| Entladeleistung | `packInputPower` (Fluss B) | derived | Sieben andere Projekte stimmen zur Richtung überein. Am 2026-12-10 gegen 15:23 zeigte eine Abfrage 799 W in diesem Feld. Gleichzeitig fiel die Akku-Spannung von 47,7 V auf 46,0 V, und der Netzbezug des Zählers sank um etwa 1,4 kW. Kein Abgleich mit der App. |
| Netto-Akkuleistung | `outputPackPower` minus `packInputPower` | hypothesis | Positiv beim Laden. Das Vorzeichen ist nicht bestätigt. Eine andere Integration verwendet das umgekehrte Vorzeichen (Abschnitt 11). |

> **Warnung.** Die Entladerichtung ist nicht gegen die App bestätigt. In derselben Minute stieg der Ladestand von 10 % auf 11 %. Die Entladung bewegte nur etwa 5,7 Wh, zu wenig, um in 1-%-Schritten sichtbar zu werden. Die Daten bestätigen oder widerlegen die Richtung an dieser Stelle also nicht. Fluss A zeigte während der Entladung 0 W. Das ist genau das, was die Ladeablesung vorhersagt.

### Frühere Aussagen

Frühere Versionen der Integration haben die Akkurichtung mehrfach angegeben. Die Änderungen stehen in [CHANGELOG.de.md](../CHANGELOG.de.md).

| Version | Aussage | Ergebnis |
|---|---|---|
| 0.3.0b2 | Flüsse vertauscht: `outputPackPower` Laden, `packInputPower` Entladen | Ohne App-Abgleich angegeben. |
| 0.3.0b3 | Vertauschung zurückgenommen. Richtung „nicht validiert“. Beide Flüsse neutral benannt (Fluss A, Fluss B). | Die frühere Aussage wurde zurückgenommen. |
| 0.5.0 | `outputPackPower` Laden (verified), `packInputPower` Entladen (derived) | Aktueller Stand, wie in der Tabelle oben. |

Der Changelog von 0.3.0b2 nannte „Fluss A = Laden“ ohne App-Abgleich. Version 0.3.0b3 hat diese Aussage zurückgenommen. Version 0.5.0 hat die Laderichtung auf Grundlage eines App-Werts und externer Quellen wieder aufgenommen. Die Entladerichtung bleibt schwächer belegt. Die älteren Changelog-Einträge werden nicht umgeschrieben.

## 5. Tagessummen und App-Abgleich

Die App zeigt Tagessummen für Akku-Eingang und -Ausgang, Ein- und Ausgang zum Haus und weitere Werte. Die Cloud hat `todayEnergy` (in Wh) und eine Reihe von `...Cycle`-Feldern.

**App-Ablesungen (von Hand notiert, nicht exportiert):**

| Ablesung | Datum und Uhrzeit | Akku-Eingang (Wh) | Akku-Ausgang (Wh) | Eingang PC, App-Bezeichnung (Wh) | Ausgang zum Haus (Wh) | Inselstromanschluss (Wh) | Netz- und Dach-PV-Eingang (Wh) |
|---|---|---|---|---|---|---|---|
| A | früher, vorläufig; Uhrzeit nicht notiert | 239 | 77 | - | - | - | - |
| B | 2026-12-10, gegen 16:30 | 249,09 | 144,35 | 0,57 | 140,35 | 179,51 | 413,96 |

**Cloud-Werte zum Zeitpunkt der Ablesung B** (eine Momentaufnahme um 16:29:42): `todayEnergy` 0,57 Wh, alle `...Cycle`-Felder 0, Akkuflüsse 0 W.

- `todayEnergy` stimmt mit dem App-Wert „Eingang PC“ der Ablesung B überein (0,57 Wh). Das ist ein übereinstimmender Wert. Im zehnminütigen Messfenster, das die Entladung von etwa 5,7 Wh einschloss, blieb `todayEnergy` bei 0,57 Wh. Es folgt also nicht dem Akkufluss. Möglich ist, dass es nur einem Eingang folgt. Status: `hypothesis`.
- Die `...Cycle`-Felder waren 0, während die App positive Tagessummen zeigte. Das spricht dagegen, dass sie die Tagessummen sind. Es ist eine Momentaufnahme und daher nicht abschließend. Status: `hypothesis`.
- Bisher bildet kein Cloud-Feld die Tagessummen der App ab. Die Integration verwendet die Cycle-Felder deshalb nicht als Summen.

**Dauermitschnitt:** Am 2026-12-10 um 16:30 wurde ein Mitschnitt der Cloud-Felder im Minutentakt gestartet. Als diese Seite geschrieben wurde, lief er noch keine 60 Minuten. Er ist daher noch nicht ausgewertet.

## 6. PV-Eingänge

Eine messende Smart-Steckdose ist nach Nutzerangabe am Schuko-Anschluss des SolarFlow angeschlossen. Die physische Anschlussrichtung und ein möglicher Off-Grid-Betrieb sind nicht nachgewiesen.

| Feld | In der Cloud-Dokumentation genannt | Integration | Status | Beleg |
|---|---|---|---|---|
| `pvNum` | nein | Anzahl der PV-Eingänge | derived | In jeder Ablesung 4. Keine andere Quelle nennt den Schlüssel. |
| `solarInputPower` | ja, „solar input power“ (Summe) | PV-Gesamtleistung | verified | Ein ungefähr zeitgleicher Vergleich: App 266 W, direkte HA-Entität 270 W am 2026-12-11 gegen 09:15; Recorder 09:15:10. Abschnitt 17. |
| `solarPower1`, `solarPower2` | ja, „Solar1 / Solar2 input power“ | nicht zugeordnet, als unklar geführt | hypothesis | In der Cloud-Dokumentation genannt. In allen Ablesungen null. |
| `pvPower1`, `pvPower3` | nein | je eine Entität pro Eingang | verified | Ein App-Vergleich am 2026-12-11 um 09:12 (Abschnitt 17). |
| `pvPower2`, `pvPower4` | nein | je eine Entität pro Eingang | verified bei 0 W | Nur von einem anderen Projekt genannt. Keine Quelle verknüpft sie mit `solarPower1` bis `solarPower4`. Nur bei 0 W mit der App verglichen, eine Ablesung am 2026-12-11 (Abschnitt 17). Noch nicht bei einem Wert ungleich 0 verglichen. |
| `solarPower3`, `solarPower4` | nein | nicht zugeordnet | hypothesis | In Eigenschaftslisten anderer Projekte genannt. |

> **Warnung.** Die Integration ordnet `pvPower1` bis `pvPower4` zu, deren Namen von einem einzigen anderen Projekt stammen. Die Cloud-Dokumentation nennt stattdessen `solarPower1` und `solarPower2`, die nicht zugeordnet werden. Der App-Vergleich bestätigte `pvPower1` und `pvPower3` bei einer Ablesung, `pvPower2` und `pvPower4` nur bei 0 W. Weitere Vergleiche bei Werten ungleich 0 sind nötig, insbesondere für PV2 und PV4. Der Vergleich der Gesamtleistung belegt keine Gleichheit mit den Kanälen.

In einer früheren Momentaufnahme zeigte `solarInputPower` 11 W, während alle vier `pvPower`-Felder 0 zeigten; das bleibt ungeklärt (Abschnitt 11). Am 2026-12-11 wurde die Gesamtleistung separat direkt mit der App verglichen und PV1 und PV3 bei Tageslicht. PV2 und PV4 stimmten nur bei 0 W überein (Abschnitt 17).

## 7. Netz, Off-Grid und Ausgang

| Feld | Bedeutung | Status | Beleg |
|---|---|---|---|
| `outputHomePower` | Ausgang zum Haus, nicht Gesamtverbrauch oder Akkuleistung allein | verified | Ein ungefähr zeitgleicher Vergleich am 2026-12-11 gegen 09:15: App 202 W und direkte HA-Entität 203 W. Das bestätigt nicht die Richtung von Netzbezug oder Einspeisung. Eine frühere Abfrage mit 799 W um 15:23:39 folgte 25 s nach einem Live-Ausgang von 800 W. |
| `outputLimit`, `inverseMaxPower` | Ausgangsgrenze und maximale Wechselrichterleistung | derived | Gleiche Bedeutung in der Cloud-Dokumentation und in anderen Projekten. Beide 800 W, passend zur Entladegrenze (Abschnitt 9). |
| `gridInputPower` (`sf_grid_input_w`) | SolarFlow-AC-Eingang, nicht Netzeinspeisung oder gesamter Hausnetzbezug | derived | Eine natürliche Ladephase am 2026-12-11 gegen 16:38:20: 1000 W; Messsteckdose ca. 999,7 W, Akku-Ladeleistung 1000 W, Ausgang zum Haus und Off-Grid je 0 W, D0-Leistung von ca. 158 auf ca. 1179 W gestiegen. Der Nutzer bestätigte die Messsteckdose am SolarFlow-Schuko-Anschluss. Die Steckdose zeigt in beiden Richtungen positive Leistung. Kein App-Vergleich und keine Bestätigung weiterer Betriebsarten. Bei Neuinstallationen standardmäßig aktiv; bestehende Registereinträge behalten ihre Einstellung. |
| `gridOffPower` | Ausgang an der Off-Grid-Steckdose | derived | Nutzerbestätigung: Das Gerät hat eine Off-Grid-Steckdose. App-Tagessumme 179,51 Wh am 2026-12-10. Die Entität zeigt Leistung, der App-Wert ist eine Tagesenergie; ein Leistungsvergleich ist noch offen. |
| `gridOffPower2` | zweiter Off-Grid-Ausgang | nicht am Gerät vorhanden | Das Gerät hat nur eine Off-Grid-Steckdose (Nutzerbestätigung). Das Feld ist immer 0. Nicht zugeordnet. |
| `acOutputPower`, `dcOutputPower` | AC- und DC-Ausgang | hypothesis | Die Cloud-Dokumentation führt sie für andere Modelle. In allen Ablesungen null. |
| `invOutputPower` | Wechselrichter-Ausgang | hypothesis | Nur ein anderes Projekt. Zuordnung unklar. |
| `chargeAvailPower`, `dischargeAvailPower` | verfügbare Lade- und Entladeleistung | hypothesis | Nur in Testdaten eines anderen Projekts. Nicht verglichen. |

**Zählerintegral Smart Meter (2026-12-10, 15:14 bis 15:25).** Elf Proben der Gesamtleistung des Zählers, jeweils eine Minute auseinander und mit der Trapezregel integriert, ergeben 2255 Wh. Der Energiezähler des Zählers stieg im gleichen Zeitraum von 603 Sekunden um 2141 Wh. Die Abweichung beträgt -5 %. Der Minutentakt ist grob für die Änderung um 1,4 kW während der Entladung, was einen Teil der Abweichung erklären kann. Status: `derived`.

## 8. Weitere Felder

| Feld | Bedeutung | Status | Beleg und Hinweise |
|---|---|---|---|
| `electricLevel` | Ladestand | derived | Ladestand des Akkus in Prozent. Cloud-Dokumentation und andere Projekte stimmen zur Bedeutung überein. Passt zur Spannung in den Messungen. Kein App-Abgleich dokumentiert (Abschnitt 11). |
| `socSet` | Ziel-Ladestand | derived | Rohwert in 0,1-%-Schritten (1000 = 100 %), in allen Ablesungen konstant. Vier andere Projekte verwenden dieselbe Skala. |
| `minSoc` | Untergrenze des Ladestands | derived | Rohwert in 0,1-%-Schritten (100 = 10 %), konstant. Das Entladeereignis lief zwischen 10 % und 11 %, daher hat der Wert es nicht gestoppt. Ob er eine harte Grenze ist, ist nicht geprüft. |
| `totalVol` | Akku-Spannung | derived | Schritte von 0,01 V (Cloud-Dokumentation und drei andere Projekte). 47,70 V in der Momentaufnahme, 46,0 V am tiefsten Punkt des Entladeereignisses, 47,5 V nach der Erholung. |
| `pack.maxTemp` | Akku-Temperatur | derived | Einheit aus der lokalen Offset-Formel plausibel. Nicht per App bestätigt (siehe unten). |
| `remainOutTime` | verbleibende Ausgangszeit | hypothesis | Andere Projekte geben Minuten an. Nicht gegen Cloud oder App geprüft. 59940 ist ein Platzhalter für „keine Schätzung“. Werte im Fenster: 16, 35, 645, 1290 und 59940, ohne erkennbaren Grund wechselnd. |
| `todayEnergy` | Energie heute (Wh) | hypothesis | Siehe Abschnitt 5. |
| `chargePower` (live) | Live-Ladeleistung | hypothesis | Eine Spitze von 1084 W für 3 s ohne Änderung der Akkufelder. Integral 0,90 Wh über 10 Minuten. Nicht identifiziert. |
| `outputPower` (live) | Live-Ausgangsleistung | hypothesis | Ein Ereignis mit 800 W für etwa 27 s, passend zum Ausgang zum Haus. Integral 5,66 Wh. Bleibt Hypothese (Abschnitt 12). |
| `packState` | Zustandscode des Akkus | hypothesis | Cloud-Dokumentation: 0 Standby, 1 Eingang, 2 Ausgang. Die Beobachtungen stützen 1 nicht als einzige Bedeutung (1 kommt auch im Ruhezustand vor), siehe Abschnitt 13. Für 2 passt es zu Abschnitt 4. Nicht mit der App verglichen. |
| `gridState` | Zustand der Netzverbindung | hypothesis | Als Verbindungszustand benannt. Die Zuordnung 1 = verbunden ist nur indirekt. |
| `faultLevel` | Fehlerschwere | hypothesis | Eine Quelle nennt es. Stufen unbekannt. In allen Ablesungen null. |
| `mode`, `chargeMode`, `LCNState` | nicht zugeordnet | hypothesis | In den MQTT-Meldungen gesehen, nicht im Testfixture. Im Fenster konstant (0, 0, 1). Bedeutung unbekannt. |
| `acMode` | nicht zugeordnet (Konfiguration) | hypothesis | Im Fenster konstant 2. Bedeutung unbekannt. |
| `hyperTmp` | nicht zugeordnet | hypothesis | Andere Projekte lesen eine Temperatur in 0,1-K-Schritten. Die Cloud-Dokumentation führt das Feld nicht. |
| `batcur` | nicht zugeordnet | hypothesis | Keine Quelle definiert das Vorzeichen. Sobald es bekannt ist, könnte es eine unabhängige Prüfung der Flussrichtung sein. |

### Akku-Temperatur

Drei Lesarten desselben Rohwerts sind im Umlauf:

| Quelle | Formel | Rohwert 284,1 ergibt |
|---|---|---|
| Offizielle Cloud-Dokumentation | Wert in Kelvin | 10,95 °C |
| Andere Projekte (acht Verweise) | (Wert - 2731) / 10 °C, Rohwert in 0,1 K | -244,7 °C |
| Die Integration | Wert / 10 °C, ohne Offset | 28,41 °C |

Der Test der Integration verwendet 284,1 und erwartet 28,41 °C. Die Quellen entscheiden nicht, welche Lesart richtig ist. Die Cloud liefert Dezimalwerte (284,1), die anderen Projekte verwenden ganze Zahlen. Das macht die Übertragung fragwürdig.

> **Warnung.** Lies die Akku-Temperatur nicht als °C, bevor sie bei einer bekannten Temperatur mit der App verglichen wurde. Die Integration markiert sie seit 0.5.0 als `hypothesis`. Diese Seite stützt diesen Status für die Einheit nicht (Abschnitt 11).

## 9. Einstellungen: App und Cloud

Am 2026-12-10 gegen 16:31 wurden die Einstellungen der App von Hand mit den Cloud-Werten verglichen. Die Einstellungen wurden nur gelesen, nicht geändert.

| Einstellung in der App | Cloud-Feld | Cloud-Wert | Ergebnis |
|---|---|---|---|
| Maximale Entladung (Grenze) 800 W | `dischargeLimit` | 800 | stimmt (`verified`) |
| Maximale Ladung (Grenze) 1200 W | `chargeLimit` | 1200 | stimmt (`verified`) |
| Maximalstrom 63 A | `currentLimit` | 63 | stimmt (`verified`) |
| Fester Tarif 0,30 € je kWh | `fixPrice` | 0,3 | stimmt (`verified`) |
| Überschüssige Energie exportieren: Aus | `energyExport`, `exportLimit` | 2 und 0 | wahrscheinlich aus (`derived`). Nicht umgeschaltet. |

- Seit dem 31.12.2026 stellt die rein lesende Integration `chargeLimit`, `dischargeLimit` und `currentLimit` als Sensoren auf einem separaten HEMS-Gerät bereit; sie schreibt diese Einstellungen weiterhin nicht.
- Auf dem Gerät sind `outputLimit` und `inverseMaxPower` beide 800 W, passend zur Entladegrenze.
- **Warnung:** das `inputLimit` des Geräts ist 0. Es ist nicht die Ladegrenze. Die Ladegrenze ist `chargeLimit`.

## 10. Modellname

Die Integration nennt das Gerät **SolarFlow 800 Pro2**. Der Name ist eine feste Konstante. Der Gerätename in Home Assistant kommt aus der Cloud. Das Test-Payload hat kein Modellfeld, deshalb ist das Modell nicht durch ein Feld bestätigt. Ein anderes Projekt nennt sein Gerät „SolarFlow 800 Pro“ (ohne die 2) und gibt an, nur dieses Modell getestet zu haben. Status: `derived` aus dem Gerätenamen.

## 11. Widersprüche und Umgang damit

| Nr. | Thema | Was die Quellen sagen | Umgang |
|---|---|---|---|
| 1 | Verlauf der Akkurichtung | 0.3.0b2 hat die Flüsse vertauscht. 0.3.0b3 hat das zurückgenommen. 0.5.0 hat die Laderichtung wieder aufgenommen. | Gelöst wie in Abschnitt 4. Die Entladerichtung bleibt `derived`. |
| 2 | Behauptete geprüfte Vertauschung | Ein anderes Projekt behauptet, die beiden Akkufelder seien an diesem Modell vertauscht und das sei geprüft. Seine eigenen Konfigurationskommentare verwenden die offiziellen Namen. | Nicht als Beleg angenommen. Wäre die Vertauschung echt, wäre die Richtung in Abschnitt 4 falsch. Ein App-Abgleich entscheidet. |
| 3 | Vorzeichen des Nettowerts | Eine andere Integration verwendet positiv für Entladen. Diese Integration verwendet positiv für Laden. | Diese Seite verwendet das Vorzeichen der Integration. Vor einem Werte-Vergleich das Vorzeichen prüfen. |
| 4 | Einheit der Akku-Temperatur | Drei Lesarten (Abschnitt 8). | Offen. Ein App-Abgleich ist nötig. |
| 5 | Status der Ladestand-Felder | Die Integration und der Entitätenkatalog nennen `electricLevel`, `minSoc` und `socSet` gegen die App geprüft. Für diese Felder ist kein App-Abgleich dokumentiert. | Gelöst in 0.5.0: Die Integration stuft sie jetzt ebenfalls als `derived` ein. |
| 6 | Namen der PV-Felder | Die Cloud-Dokumentation nennt `solarPower1` und `solarPower2`. Die Integration ordnet `pvPower1` bis `pvPower4` zu (ein anderes Projekt) und führt `solarPower1` und `solarPower2` als unklar. | Teilweise gelöst für `pvPower1` und `pvPower3` durch den Vergleich vom 2026-12-11 (Abschnitt 17, je eine Ablesung). `pvPower2` und `pvPower4` nur bei 0 W. Offen: Werte ungleich 0 für alle vier Eingänge und die Zuordnung von `solarPower1` und `solarPower2`. |
| 7 | Status der Zählerwerte | Die Integration stuft die Zählerwerte als `verified` ein. Diese Seite hat einen Integralvergleich (-5 %), aber keinen dokumentierten App-Abgleich der Zählerwerte. | Gelöst in 0.5.0: Die Integration stuft die Zählerwerte jetzt als `derived` ein, wie es der Integralvergleich nahelegt. |
| 8 | Energie heute | Frühere Versionen stuften sie als `verified` ein. In 0.5.0 korrigiert. Der Entitätsschlüssel enthält „kWh“, die Einheit ist aber Wh. | `hypothesis`. Die Schlüssel werden nicht umbenannt, weil sich sonst die Entitäts-IDs ändern würden. |
| 9 | Fluss A während der Entladung | Fluss A zeigte während des Entladeereignisses 0 W. | Kein Widerspruch. Die Ladeablesung sagt 0 W während einer Entladung voraus. |
| 10 | Einzelner Ladewert | Der Wert von 11 W kam in derselben Momentaufnahme mit einem Spannungseinbruch von 0,10 V. Die Uhrzeit der App-Ablesung ist nicht notiert. | Nach der Regel (ein App-Abgleich) als `verified` belassen. Schwach, bis mehr Ladedaten vorliegen. |
| 11 | PV in einer Momentaufnahme | `solarInputPower` zeigte 11 W, während alle `pvPower`-Felder 0 zeigten. | Nicht aufgelöst. |
| 12 | Ladestand während der Entladung | Der Ladestand stieg in der Minute des Ereignisses um einen Schritt. | Offen. Ein Schritt ist grober als die Energie des Ereignisses (Abschnitt 4). |

## 12. Offene Punkte

Tests, die den Betrieb des Geräts verändern, führt der Eigentümer der Anlage aus und braucht dessen ausdrückliche Freigabe. Alles andere ist nur lesend.

| Punkt | Bedingung für den Test | Status |
|---|---|---|
| Laderichtung und Ladewert | Laden aus PV-Überschuss oder aus dem Netz. Den Ladewert der App zu Beginn und am Ende ablesen. `outputPackPower`, `electricLevel` und `todayEnergy` mitschreiben. | Eine natürliche AC-Ladephase beobachtet (Abschnitt 7); der geplante App-Vergleich und Laden aus PV-Überschuss bleiben offen. |
| Entladung mit bekannter Last | Einen bekannten Verbraucher mit bekannter Leistung einschalten, während der Akku ihn versorgt. App und Cloud gleichzeitig ablesen. | Nur ein Ereignis. |
| Vorzeichen des Netto-Akkuwerts | Ergibt sich aus den beiden vorstehenden Tests. | Offen. |
| PV-Eingänge | Tageslicht. `solarInputPower`, `pvPower1` bis `pvPower4`, `solarPower1` und `solarPower2` sowie den App-Wert je Eingang gleichzeitig ablesen. | `pvPower1` und `pvPower3` einmal am 2026-12-11 verglichen (Abschnitt 17). `pvPower2` und `pvPower4` nur bei 0 W verglichen. Offen. |
| PV2 und PV4 bei Werten ungleich 0 | Tageslicht. Den App-Wert und den Integrationswert für `pvPower2` und `pvPower4` gleichzeitig ablesen, bei einem Wert über 0 W. | Noch nicht verglichen. |
| Einheit der Akku-Temperatur | Zwei Ablesungen bei bekannten Temperaturen, mit der App verglichen. | Offen. |
| Energie heute | Die Tagesbilanz der App in Wh über ein festes Fenster nachbilden. Prüfen, ob `todayEnergy` einem Eingang folgt. | Nicht nachgebildet. |
| Verbleibende Ausgangszeit | Mit der Anzeige der App während einer Entladung vergleichen. Die Einheit bestätigen. | Offen. |
| Off-Grid-Steckdose | Off-Grid-Last mit bekannter Leistung. | Nutzerbestätigt; Gerät hat eine Steckdose. |
| Live-Werte `outputPower` und `chargePower` | Mit der App bei Lade- und Entladeereignissen vergleichen. | Hypothesen. |
| Exportschalter | Nicht Teil dieser Tests. Nur mit ausdrücklicher Freigabe des Eigentümers. | Nicht umgeschaltet. |
| Dauermitschnitt | Nach mindestens 60 Minuten auswerten: Änderungen je Feld und ihre Zeitpunkte, nur aggregiert. | Läuft. Noch nicht ausgewertet. |

## 13. Zustandscodes

`packState` (Akku), `gridState` (Netzverbindung) und `faultLevel` (Fehlerschwere) sind Hypothesen. Sie werden deaktiviert angelegt, in der Diagnose-Kategorie.

| Feld und Code | Beobachtung | Einstufung |
|---|---|---|
| `packState` 0 | Nicht beobachtet. | Offen. Bedeutung nicht gesichert. Die Cloud-Dokumentation nennt es „Standby“. |
| `packState` 1 | Beim Laden und im Ruhezustand gesehen. | Die Dokumentation nennt es „Eingang“. Eine einzige Bedeutung passt nicht zu beiden Fällen, deshalb wird 1 nicht als „Laden“ gelesen. |
| `packState` 2 | Passt in den Beobachtungen zuverlässig zur Entladung. | Passt zur Entladerichtung in Abschnitt 4. Nicht mit der App verglichen, deshalb bleibt der Status `hypothesis`. |
| `gridState`, `faultLevel` | Keine neuen Beobachtungen in diesem Release. | Unverändert, siehe Abschnitt 8. |

Der Wert wird unverändert als Zahl angezeigt. Eine Textbezeichnung wäre eine Deutung, die die Daten noch nicht stützen.

## 14. Abfrage-Intervalle

Das Abfrage-Intervall der Cloud wurde auf 10, 30 und 60 Sekunden gesetzt. Jede Einstellung lief 5 Minuten, alle Antworten waren erfolgreich.

| Intervall | Anfragen in 5 Minuten | HTTP-Status | Mediane Antwortzeit |
|---|---|---|---|
| 10 s | 30 | 200 in allen Fällen | 203 ms |
| 30 s | 10 | 200 in allen Fällen | 140 ms |
| 60 s | 5 | 200 in allen Fällen | 145 ms |

- Keine Drosselung beobachtet.
- Der Test zeigt, dass die Cloud in allen drei Intervallen antwortet. Er zeigt nicht, dass die Werte bei kürzeren Intervallen frischer sind. **Die Frische ist nicht belegt.** Die Aktualisierungsrate der Cloud ist aus diesem Test nicht bekannt.
- Quelle: Testnotizen des Betreuers. Die Rohdaten liegen nicht im Repository, und das Testdatum ist nicht festgehalten. Die Werte gelten als vorläufig, bis aggregierte Daten veröffentlicht sind.

## 15. Energiesummen

- `sf_pack_charge_total_kwh` und `sf_pack_discharge_total_kwh` werden aus der Akku-Leistung integriert: Laden aus Fluss A (`outputPackPower`), Entladen aus Fluss B (`packInputPower`). Die Integration verwendet die Trapezregel zwischen zwei aufeinanderfolgenden Abfragen. Eine Lücke über 180 Sekunden wird nicht integriert, weil die Leistung dazwischen unbekannt ist.
- `sf_pv_total_kwh` ist die Summe der vier PV-Kanäle (Felder `pvPower1` bis `pvPower4`, dargestellt als `sf_pv1_power_w` bis `sf_pv4_power_w`), über das Abfrageintervall integriert. Sie verwendet nicht `solarInputPower`. Status `derived`; standardmäßig aktiviert. Die Kanäle 2 und 4 sind noch nicht bei einem Wert ungleich 0 verglichen.
- Die Cloud liefert keinen Energiezähler für Akku oder PV. Die Summen sind daher Schätzungen, und der Abtastfehler des Abfrage-Intervalls bleibt.
- Die Zählerprüfung in Abschnitt 7 ergibt -5 % für eine Integration derselben Art über 603 Sekunden mit Minutenproben. Für die Akku-Summen gibt es keinen Vergleich mit der App oder einem Zähler; ihr Fehler ist daher nicht gemessen.
- Status: Berechnete Akku-Energiesummen und PV-Energiesumme `derived` (abgeleitet). Offen für die PV-Energie: der Vergleich mit den Tagessummen der App und Werte ungleich 0 bei den Kanälen 2 und 4.

## 16. Reproduzierbarkeit

**Im Repository.** `custom_components/zendure_cloud/client/mapping.py` enthält die Zuordnung und den Status jedes Felds. `tests/test_mapping.py` schlägt fehl, wenn ein Cloud-Feld weder zugeordnet noch mit Begründung ausgelassen ist. `tests/fixtures/snapshot.json` ist ein Test-Payload. [entity-catalog.de.md](entity-catalog.de.md) zeigt, welches Feld zu welcher Entität wird und warum andere nicht.

**Nicht im Repository.** Die Mitschnitt- und Auswertungsskripte werden nicht veröffentlicht, weil sie das Konto benötigen. Sie tun drei Dinge: die Cloud-Details einmal pro Minute abfragen und Zeit und Werte speichern, die MQTT-Energiemeldungen mit Zeitstempel aufzeichnen und Änderungen je Feld sowie Integrale berechnen. Die folgenden Schritte beschreiben das Verfahren, damit es wiederholt werden kann.

**Schritte.**

1. Nur lesen. Keine Schreibanfragen. Nur die Detailabfrage und das passive MQTT-Abonnement verwenden.
2. Die Gerätedetails einmal pro Minute abfragen, im gleichen Takt wie die Integration. Zeitstempel und die Felder aus den Abschnitten 4, 6, 7 und 8 speichern.
3. Die MQTT-Energiemeldungen mit Zeitstempel aufzeichnen. Im Fenster vom 2026-12-10 waren es etwa sieben pro Minute.
4. Die App-Werte am Anfang und am Ende eines Fensters notieren, mit Datum, Uhrzeit und den Bezeichnungen der App. Keine Kontonamen aufschreiben.
5. Auswerten: Änderungen je Feld und ihre Zeitpunkte. Leistungsintegrale (Trapezregel für die Abfragen, Halten des letzten Werts für die MQTT-Meldungen). Die Energiesummen mit dem Energiezähler des Zählers vergleichen.
6. Nur aggregierte Ergebnisse veröffentlichen. Keine Rohdaten mit Kennungen.

**Grenzen.** Eine Minutenabfrage kann Ereignisse kürzer als eine Minute nicht zeitlich auflösen. Der Zeitpunkt kurzer Ereignisse kommt nur aus den MQTT-Meldungen.

## 17. Abgleich mit der App

Am 2026-12-11 wurden die Werte der App von Hand notiert und mit den Werten der Integration verglichen. Jede Zeile nennt die Ablesezeit, den App-Wert, den Integrationswert und die Abweichung (Integration minus App). Der Status ist der, den die Integration dem Feld zuweist.

| Feld | Ablesezeit | App | Integration | Abweichung | Status |
|---|---|---|---|---|---|
| PV1-Leistung (`pvPower1`) | 2026-12-11, 09:12 | 110 W | 111 W | +1 W | verified |
| PV3-Leistung (`pvPower3`) | 2026-12-11, 09:12 | 125 W | 126 W | +1 W | verified |
| PV2-Leistung (`pvPower2`) | 2026-12-11, Uhrzeit nicht angegeben | 0 W | 0 W | 0 W | derived |
| PV4-Leistung (`pvPower4`) | 2026-12-11, Uhrzeit nicht angegeben | 0 W | 0 W | 0 W | derived |
| PV1-Leistung (`pvPower1`) | 2026-12-11, 09:15 | nicht abgelesen | 136 W | nicht verglichen | siehe 09:12 |
| PV3-Leistung (`pvPower3`) | 2026-12-11, 09:15 | nicht abgelesen | 134 W | nicht verglichen | siehe 09:12 |
| PV-Gesamtleistung (`solarInputPower`, `sf_pv_power_w`) | 2026-12-11, gegen 09:15 | 266 W | 270 W (direkte HA-Entität; Recorder 09:15:10) | +4 W | verified |
| Akku-Ladeleistung (`outputPackPower`) | 2026-12-11, 09:15 | 64 W | 67 W | +3 W | verified |
| Ausgang zum Haus (`outputHomePower`, `sf_home_power_w`) | 2026-12-11, gegen 09:15 | 202 W | 203 W (direkte HA-Entität) | +1 W | verified |
| Netzbezug heute, Summe der Messkreise (`meter_energy_today_kwh`) | 2026-12-11, 09:21 | 29,03 kWh | 29,03 kWh | 0 kWh | derived |
| Eingang PC, Energie des Tages (`todayEnergy`) | 2026-12-10, 16:30 | 0,57 Wh | 0,57 Wh | 0 Wh | hypothesis |

**Hinweise zur Tabelle.**

- Die Werte der App wurden von Hand zu leicht unterschiedlichen Zeiten abgelesen. Die Zeiten sind ungefähr.
- PV2 und PV4: App und Integration zeigten je 0 W (Ablesung 2026-12-11, Uhrzeit nicht angegeben). Der Vergleich umfasst nur 0 W. Ein Vergleich bei einem Wert ungleich 0 steht noch aus.
- Gegen 09:15 zeigte die direkte HA-Gesamtleistungsentität aus `solarInputPower` separat 270 W, im Recorder um 09:15:10 belegt; die ungefähr zeitgleich abgelesene App zeigte 266 W. PV1 und PV3 zeigten ebenfalls 136 W und 134 W, zusammen 270 W; diese Summe ist nicht die Grundlage für den direkten Feldvergleich und belegt keine Gleichheit mit den Kanälen. Deren App-Werte um 09:15 wurden nicht abgelesen; der Kanalvergleich stützt sich auf 09:12.
- Die App zeigt eine Netzeinspeisung von 2,8 kWh. Der Einspeisezähler des Zählers (`meter_export_today_kwh`) zeigt 0 kWh. Beide stimmen nicht überein. Offen.
- Die App zeigt außerdem einen Tageswert von 29,18 kWh Netzverbrauch. Er wurde nicht direkt verglichen.

**Methode.** Ein Momentanwert wird mit einem ungefähr zeitgleich abgelesenen App-Wert verglichen. Tageswerte werden aus der Statistik (Stundenmittel) seit 0:00 integriert, sobald die Stunden geschlossen sind. Der Abgleich der Tageswerte steht noch aus.

**Ausdrücklich offen.** PV2 und PV4 bei Werten ungleich 0: noch nicht verglichen. Tagesenergien Solar, Akku geladen und entladen, Ausgang zum Haus und Inselstrom (Off-Grid-Steckdose). Die Werte der App für die Off-Grid-Steckdose sind 60,05 Wh, 29,93 Wh, 16,5 Wh, 32,89 Wh und 115,17 Wh. Keiner davon ist mit der Integration verglichen.

**Grenzen.** Eine Ablesung je Feld ist kein Stabilitätstest. Der PV-Abgleich stützt sich je Feld auf eine Ablesung. PV2 und PV4 wurden nur bei 0 W verglichen.
