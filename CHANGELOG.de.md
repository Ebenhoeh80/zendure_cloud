# Changelog

> English primary version: [CHANGELOG.md](CHANGELOG.md) · Deutsche Fassung: [CHANGELOG.de.md](CHANGELOG.de.md) · Version française: [CHANGELOG.fr.md](CHANGELOG.fr.md) · Versión en español: [CHANGELOG.es.md](CHANGELOG.es.md)

## [Unreleased]

- Geteilte Geräteerkennung gehärtet: Ein 401 bleibt Authentifizierungsfehler und löst die Reauthentisierung aus; fehlerhafte oder malformierte einzelne HEMS-/Shared-Systemdetails verwerfen keine erfolgreichen Systeme mehr.
- HEMS-/Shared-Heimsystem-Paging bis zu API-Seiten-/Next-Indikatoren oder dem Ende der 50er-Seite ergänzt.
- Neukonfiguration auf password-only umgestellt, damit ein bestehendes Konto nicht editierbar wirkt, obwohl kein Kontowechsel unterstützt wird.
- Sicheres Zurücksetzen auf das 60-Sekunden-Pollintervall bei malformierten Legacy-Optionswerten ergänzt.
- Meter-/HEMS-Feldabdeckung ergänzt und API-/Engineering-, HEMS-off-, HACS- und Temperatur-Evidenzdoku korrigiert.
- Historische Fakten des Vorgängers `Zendure-HAOS` archiviert: Developer-Route-/MQTT-Mitschrift, ADB-Recherche und Migration zur HTTPS-only-Integration `zendure_cloud` sind dokumentiert; keine Zugangsdaten, Seriennummern oder Rohmitschnitte hinzugefügt.
- Reset-Semantik für den SolarFlow-Tageswert `sf_today_energy_kwh` korrigiert: Die Entität verwendet jetzt `SensorStateClass.TOTAL` mit `last_reset` bei UTC-Midnight, konsistent mit den D0-Tageszählern. Live-HAOS-Verifikation am 28.12.2026 bestätigte das Reset-Attribut und verhindert, dass Rücksprünge als negative SolarFlow-Erzeugung interpretiert werden.

## [2.1.0] - 2026-12-31

- `sf_output_power_w` und `sf_charge_power_w` aus HTTPS-Detailfeldern (`outputPower`/`chargePower`) als `hypothesis`-Diagnosesensoren wiederhergestellt, standardmäßig deaktiviert, weil Live-Ablesungen 0 zeigten, obwohl der Akku Ladungsleistung meldete.
- Rein lesende HEMS-Systemgrenzen (`hems_charge_limit_w`, `hems_discharge_limit_w`, `hems_current_limit_a`) aus `hems/system/detail` auf einem separaten HEMS-Gerät ergänzt; Live-Werte stimmten mit der App überein (1200 W Ladegrenze, 800 W Entladegrenze, 63 A). HEMS-Fehler blockieren die Abfrage von Zähler oder SolarFlow nicht. Der entfernte MQTT-Binärsensor `sf_hems_active` bleibt ohne bestätigtes HTTPS-Äquivalent nicht verfügbar.

## [2.0.0] - 2026-12-30

- MQTT-Live-Feed, HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` nach Maintainer-Review entfernt, weil das Broker-Zertifikat keine Hostnamenprüfung besteht. Die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen (`iot_class: cloud_polling`) und hat keine Laufzeit-Abhängigkeit von Drittanbietern. Entfernte Entitäten können bei Upgrades verwaiste Entity-Registry-Einträge hinterlassen; diese bitte manuell löschen.
- WSL-Setup- und Testskripte für wiederholbare Linux-/`fcntl`-Prüfung ergänzt, einschließlich Python 3.14 und kompatibler HAOS-Test-Pin.
- Setup-Retry-Diagnostics sowie Migration-/Dynamic-Device-/Diagnostics-Regressionen ergänzt.
- 95-%-Coverage-Gates für das gesamte Integrationspaket und einen Release-Preflight für Manifest-/Tag- sowie mehrsprachige Changelog-Konsistenz ergänzt.
- Rein lesenden Umfang für den D0 und die HEMS-bewusste SolarFlow-Steuerungsprüfung dokumentiert. Der D0 wird ausdrücklich als Messgerät ohne Schreibanfragen behandelt; `socSet`, `minSoc` und `inverseMaxPower` sind nur als künftige Kandidaten für ein separates Steuerungsprojekt ausgewiesen. Keine Laufzeitänderung.
- Reine Dokumentationsfolgen zum veröffentlichten `1.0.2`: aktueller Release-Status und eine Preflight-Checkliste vor dem Taggen.

## [1.0.3] - 22.12.2026

- Live-MQTT-Lebenszyklus mit Feed-Generation-Ungültigmachung und Live-Value-Timeout-Callbacks gehärtet.
- Setup-Retry-Diagnostics, Dynamic-Device-Shrink/Re-add und TLS-No-CERT-NONE-Regressionsabdeckung ergänzt.
- Release-Konsistenz, WSL-/HAOS-Testumgebung und vollständige Integrations-Coverage-Gates ergänzt.
- D0-Reinleseumfang und HEMS-bewusste SolarFlow-Steuerungsgrenzen in getrennten englischen/deutschen Plänen dokumentiert.
- Bestehendes Geräte-, MQTT- und Cloud-Verhalten unverändert rein lesend gehalten; kein Geräteschreibpfad ergänzt.

## [1.0.2] - 2026-12-17

- Paho-Zertifikatskettenprüfung gegen die eingebettete Zendure-EMQ-RootCA für verifiziertes MQTT-TLS durchgesetzt; der Hostnamenabgleich bleibt nur nach dem separaten Host-Allowlist- und Ketten-Preflight deaktiviert, und der reine Verschlüsselungs-Fallback wurde entfernt.
- README, SECURITY, API-/Engineering-Hinweise, Reifeprüfungs-/Roadmap-Statustexte und Optionsübersetzungen mit dem verifizierten TLS-Verhalten abgeglichen.
- Öffentlichen Next-Steps-Plan, Windows-/WSL-Testablauf und Dokumentationsindex ergänzt; veraltete 1.0.1- und doppelte Dokumentationseinträge korrigiert.

## [1.0.1] - 2026-12-16

- Hassfest-Manifestkorrektur: cryptography als Integrationsanforderung entfernt, da es bereits von Home Assistant bereitgestellt wird; Gold-Qualitätsmetadaten und Manifestreihenfolge beibehalten.

## [1.0.0] - 2026-12-16

- Erstes stabiles rein lesendes Release: Live-verifiziertes MQTT-TLS-Pinning für die private Zendure-EMQ-RootCA, 12-Zyklen-Live-HAOS-Heartbeat-/Reload-Soak, Gold-Qualitätsmetadaten und vollständige HACS-/Marketplace-Release-Artefakte.
- Der HEMS-Status wird ausschließlich aus frischen MQTT-`properties/energy`-Heartbeats abgeleitet und läuft 60 Sekunden nach der letzten Meldung ab.
- HEMS-off-Discovery bleibt durch direkte rein lesende Detailabfragen und Wiederherstellung aus dem HA-Geräteregister stabil.

## [0.13.1] - 2026-12-16

- HEMS-Heartbeat-Timeout und Binary-Sensor-Registry-Regressiontests korrigiert. Das Laufzeitverhalten gegenüber 0.13.0 bleibt unverändert.

## [0.13.0] - 2026-12-16

- Binärsensor `sf_hems_active` je SolarFlow ergänzt. Der rein lesende Status wird ausschließlich aus aktuellen MQTT-`properties/energy`-Heartbeat-Meldungen abgeleitet und fällt 60 Sekunden nach der letzten Meldung auf aus.
- Fix: Bekannte Geräte (Smart Meter D0 und SolarFlow) werden weiterhin über rein lesende Detail-Endpunkte abgefragt, wenn Zendure die Geräte nach dem Deaktivieren von **Zum HEMS hinzufügen** nicht mehr in Konto- oder HEMS-Geratelisten aufführt. Bestehende Geräte-Registereinträge dienen nach einem Neustart zur Wiederherstellung der Geräte-ID; Entitäten werden erst nach einem fehlgeschlagenen direkten Detailabruf und Ablauf der bestehenden 120-Sekunden-Haltezeit nicht verfügbar.
- Sicherheits-/Qualitäts-Quick-Wins: temporäre Geräte-ID-Felder aus Diagnostics entfernt, strikte mypy-Prüfung und 95-%-Client-Coverage-Gate ergänzt.

## [0.12.0] - 2026-12-15

- Optionaler MQTT-TLS-Modus auf Port 8883 ergänzt. Klartext-TCP auf Port 1883 bleibt Standard und kompatibler Modus.
- Der Live-Test hat verschlüsselten Transport auf 8883 erreicht, die Zertifikatsprüfung konnte aber nicht belegt werden. 0.12.0 verwendet daher TLS ohne Zertifikatsprüfung; das ist ein dokumentiertes Sicherheitsrisiko.
- MQTT-Credentials und das bestehende 120-Sekunden-Liveoverlay bleiben unverändert. Die Option lädt die Integration neu und ergänzt weder App-Token-, Schreib- noch Steuerungslogik.


## [0.11.0] - 2026-12-15

- Rein lesende Per-Pack-Entities für SOC, Leistung, Strom, Packzustand und Heizzustand für Packs 1–8 ergänzt. Direkte `power`-Felder werden bevorzugt; fehlt das Feld, wird die Leistung aus signiertem `batcur × totalVol / 100` abgeleitet. Pack-Seriennummern werden nicht angezeigt.
- HTTP- und MQTT-Mapping für verschachtelte `packData` ergänzt; signed 16-bit-Strom wird in Ampere konvertiert und Evidence-Status gesetzt.
- Passwortlogin bleibt die primäre, vollständige HTTP-Sitzung; App-Token bleibt ausschließlich Discovery/MQTT-Fähigkeit.

## [0.10.0] - 2026-12-15

- Passwort-MQTT-Überlagerungen für SolarFlow-SOC, SOC-Grenzen, PV, Batterie-Lade-/Entladeleistung, AC-/Netzeingang, Haus-/Off-grid-Ausgang, Packspannungs-/Zellendaten und Restzeiten ergänzt. Die HTTP-Detailabfrage bleibt die vollständige Quelle; Livewerte werden höchstens 120 Sekunden überlagert.
- Rein lesende Entitäten für Batterypack-Anzahl (`sf_pack_num`) und verbleibende Eingangszeit (`sf_remaining_input_min`) ergänzt. Beide benötigen keine Schreiboperationen.
- Qualität: synthetische Feldabdeckung und Live-Prüfung mit Passwort-HTTP/MQTT sind grün; kein App-Token-Login, kein Schreibbefehl und keine Steuerungsfunktion wurde ergänzt.

## [0.9.2] - 2026-12-15

- Fix: Die beiden D0-Tagesenergiewerte verwenden jetzt `SensorStateClass.TOTAL` mit UTC-Mitternachts-`last_reset` (01:00 CET / 02:00 CEST). Dadurch werden beobachtete Einschnitte um 1 Uhr als Tagesreset erkannt statt als negativer Energiezuwachs. Der Reset wurde am 13. und 14. Dezember 2026 live für Netzbezug und Einspeisung verifiziert; bestehende negative Langzeitstatistiken werden nicht rückwirkend umgeschrieben. README und Engineering-Doku unterscheiden jetzt Tageswerte und kumulierte Lebensdauerzähler, damit ein Wert wie `19859 kWh` nicht als Tages- oder Jahresverbrauch missverstanden wird.
- Fix: Cloud-Messwerte akzeptieren jetzt endliche numerische Strings und verwerfen boolesche, leere, `NaN`-, positive-Unendlich- und negative-Unendlich-Werte. Bestehende Entitätsschlüssel und eindeutige IDs bleiben unverändert.

## [0.9.1] - 2026-12-14

- Quick Wins: Evidenzstatus von PV2/PV4, Off-Grid-Steckdose und Akku-Temperatur auf `derived` korrigiert, Zusätze zu "unbestätigt" aus sauberen Entitätsnamen entfernt und den dynamischen Gerätetest in den Quality-Scale-Metadaten belegt.

## [0.9.0] - 2026-12-12

- Der öffentliche RSA-Schlüssel aus dem Protokoll der Zendure-Android-App ist in der Integration enthalten; Einrichtung und Neu-Konfiguration fragen ihn nicht mehr ab. Bei Einträgen der Version 1 wird eine doppelte Kopie entfernt, wenn sie dem eingebetteten Schlüssel entspricht; abweichende alte Schlüssel bleiben aus Kompatibilitätsgründen erhalten. Der öffentliche Schlüssel ist Teil des öffentlichen Integrationscodes; Kontozugangsdaten bleiben lokal. Der Schlüssel stammt aus Protokollversion 7.2.0; andere Plattform- oder Regionsvarianten wurden nicht unabhängig geprüft, und eine serverseitige Rotation kann ein Update erfordern.
- Die SolarFlow-AC-Eingangsleistung (`gridInputPower`, `sf_grid_input_w`) ist `derived`, nicht per App verifiziert: In einer natürlichen Ladephase am 2026-12-11 gegen 16:38:20 zeigte sie 1000 W gegenüber ca. 999,7 W an der Messsteckdose. Bei Neuinstallationen standardmäßig aktiv; bestehende Registereinträge behalten ihre Einstellung. Das ist weder Netzeinspeisung noch gesamter Hausnetzbezug; die Steckdose zeigt in beiden Richtungen positive Werte, weitere Betriebsarten bleiben ungeprüft.

- Der Ausgang zum Haus (`outputHomePower`, `sf_home_power_w`) ist anhand eines ungefähr zeitgleichen Vergleichs am 2026-12-11 gegen 09:15 verifiziert: App 202 W, direkte Home-Assistant-Entität 203 W. Das ist der Ausgang zum Haus, nicht der Gesamtverbrauch oder die Akkuleistung allein; die Richtung von Netzbezug und Einspeisung ist damit nicht bestätigt.

- Die PV-Gesamtleistung (`solarInputPower`, `sf_pv_power_w`) ist anhand eines ungefähr zeitgleichen Vergleichs am 2026-12-11 gegen 09:15 verifiziert: App 266 W, direkte Home-Assistant-Entität 270 W (Recorder um 09:15:10). Bei Neuinstallationen standardmäßig aktiv; bestehende Registereinträge behalten ihre Einstellung. Die PV-Energie wird weiterhin aus PV1–PV4 integriert und ist noch nicht mit den Tagessummen der App verglichen.

## [0.8.0] - 2026-12-11

- Neu: Die PV-Energie gesamt wird aus den vier PV-Kanälen berechnet und bei neuen Installationen standardmäßig aktiviert. Sie kann im Energie-Dashboard als Solarquelle gewählt werden. Der Wert ist eine Schätzung; er wird noch nicht mit den Tagessummen der App verglichen.
- Geändert: Die PV-Energie gesamt verwendet nicht mehr `solarInputPower`, dessen Bedeutung nicht bestätigt ist. Sie summiert PV1 bis PV4; ein fehlender Kanal zählt als 0 W. Der Zusatz „(unbestätigt)“ entfällt aus dem Namen. Entitäts-Schlüssel und eindeutige IDs bleiben unverändert.
- Fix: Die Energie-Summen werden bei jedem Abfrageintervall mindestens alle 60 Sekunden gespeichert; vorher konnten kurze Abfrageintervalle das Speichern bis zum Herunterfahren verschieben.

## [0.7.3] - 2026-12-11

- Fehlerbehebung: Eine fehlerhafte Live-Nachricht beendet den MQTT-Empfang nicht mehr; fehlerhafte Schlüsseldaten melden einen klaren Fehler.
- Tests: Die Fehlerpfade des MQTT-Feeds, der Schlüsselauswertung und der Ausfälle der Cloud sind abgedeckt.
- Qualität: Ein Gerät, das nach der Einrichtung erscheint, wird ohne Neuladen hinzugefügt (getestet).

## [0.7.2] - 2026-12-11

- PV2 und PV4 sind gegen die App bestätigt (verifiziert). Grundlage ist eine Ablesung der App am 2026-12-11 (Uhrzeit nicht angegeben), die für beide Kanäle 0 W zeigte; die Integration zeigte ebenfalls 0 W. Beide Entitäten sind bei Neuinstallationen standardmäßig aktiv; bestehende Entitäten behalten ihre Einstellung. Ein Abgleich bei einem Wert ungleich 0 steht noch aus. Die PV-Summe bleibt eine Hypothese.
- Die Bezeichnung „(unbestätigt)“ entfällt bei „PV2-Leistung“ und „PV4-Leistung“. Entitätsschlüssel und eindeutige IDs bleiben unverändert.
- Dokumentation: Der Nachweis ([FINDINGS.de.md](docs/FINDINGS.de.md), Abschnitt 17) und der [Entitätskatalog](docs/entity-catalog.de.md) führen PV2 und PV4 bei 0 W. Die README nennt beide als verifizierte PV-Eingänge mit dem Hinweis „0 W zum Zeitpunkt der Ablesung“.
- Fix: Ein vorübergehender Lesefehler setzt die Energiesummen nicht mehr auf null; die Summen werden mit kurzer Verzögerung und beim Herunterfahren gespeichert.

## [0.7.1] - 2026-12-11

- PV1 und PV3 sind gegen die App bestätigt (verifiziert): Die App zeigte 110 W für PV1 und 125 W für PV3, die Integration 111 W und 126 W (2026-12-11, 09:12). Beide Entitäten sind standardmäßig aktiv. PV2 und PV4 bleiben Hypothesen, ebenso die PV-Summe.
- Erkenntnis: Der Abgleich mit der App ist in der Dokumentation aufgenommen: je Feld Ablesezeit, App-Wert, Integrationswert und Abweichung. Siehe [FINDINGS.de.md](docs/FINDINGS.de.md), Abschnitt 17, und den [Entitätskatalog](docs/entity-catalog.de.md). Tageswerte sind noch nicht verglichen.
- Korrektur: Die Netzeinspeisung der App (2,8 kWh) stimmt nicht mit dem Einspeisezähler überein (0 kWh); offen. Die Netzbezug-Summe stimmt mit der App überein (29,03 kWh).

## [0.7.0] - 2026-12-11

- Das Abfrage-Intervall der Cloud ist einstellbar: Einstellungen > Geräte & Dienste > Zendure Cloud (read-only) > Konfigurieren, Feld „Abfrage-Intervall“. Standard 60 Sekunden, Bereich 10 bis 300 Sekunden. Kürzere Intervalle senden mehr Anfragen an die Zendure-Cloud.
- Berechnete Energiesummen des Akkus für das Energie-Dashboard: „Akku geladen gesamt (berechnet)“ und „Akku entladen gesamt (berechnet)“. Sie werden aus der Akku-Leistung zwischen zwei Abfragen integriert (Trapezregel). Eine Lücke länger als 180 Sekunden wird nicht integriert, weil die Leistung dazwischen unbekannt ist. Die PV-Energiesumme (berechnet, unbestätigt) ist eine Hypothese und standardmäßig deaktiviert.
- Ein Gerät kann nur entfernt werden, wenn die Cloud es nicht mehr liefert.
- Fehlermeldungen nutzen Übersetzungsschlüssel im exceptions-Block und sind damit übersetzbar.
- Erkenntnis: Einige bestehende Entitäts-IDs stimmen nicht mit ihren Namen überein. Ursache ist die frühe Namensgebung. Die Zuordnung der Werte erfolgt über die eindeutige ID, nicht über die Entitäts-ID. Die IDs bleiben unverändert, damit Automationen nicht brechen: `akku_ladeleistung` ist die Akku-Entladeleistung, `akku_entladeleistung` ist die Akku-Ladeleistung, `netzeinspeisung` ist die AC-Gesamteingangsleistung.
- Erkenntnis: Der Akku-Zustandscode 2 entspricht zuverlässig der Entladung; 1 kommt sowohl beim Laden als auch im Ruhezustand vor; 0 wurde nicht beobachtet. Der Wert wird unverändert als Zahl angezeigt; es gibt keine Klartext-Zuordnung.
- Messung: Abfrage-Intervalle von 10, 30 und 60 Sekunden wurden je 5 Minuten getestet. Alle Antworten waren erfolgreich. Die Frische der Werte ist damit nicht belegt.

## [0.6.0] - 2026-12-10

- Französisch und Spanisch für die Oberfläche der Integration (Einrichtung, Entitäten, Reparaturen, Fehlermeldungen) und für alle öffentlichen Dokumente. Englisch bleibt die Primärfassung; Deutsch, Französisch und Spanisch haben gleichwertigen Inhalt. Die Übersetzungen sind maschinell erstellt und noch nicht von Muttersprachlern geprüft.
- Ein Übersetzungstest prüft, dass jede Sprache dieselben Schlüssel hat wie Englisch.

## [0.5.1] - 2026-12-10

- Korrektur: Die Entität für eine zweite Off-Grid-Steckdose (`sf_off_grid_2_w`), seit 0.3.0b1, war falsch. Das Gerät hat nur eine Off-Grid-Steckdose. Die Entität wird entfernt; der Setup-Test legt jetzt 40 statt 41 Entitäten an. Eine bereits angelegte Entität bleibt im Entitätenregister als nicht verfügbar stehen und kann dort gelöscht werden.
- Die Off-Grid-Steckdose (`sf_off_grid_w`, „Off-Grid-Steckdose“) ist verifiziert: Der Betreuer hat bestätigt, dass das Gerät eine Off-Grid-Steckdose hat, und die Tagessumme der App von 179,51 Wh am 2026-12-10 ist festgehalten. Eine Tagessumme ist eine Energie, kein Vergleich von Leistungswerten; dieser Vergleich ist noch offen. Bei Neuinstallationen ist die Entität standardmäßig aktiv; bestehende Registereinträge behalten ihre Einstellung.

## [0.5.0] - 2026-12-10

- Live-Werte über den MQTT-Broker der Zendure-Cloud für Smart Meter und SolarFlow, zwischen den Abfragen alle 60 Sekunden. Nur lesend: Die Integration abonniert nur und veröffentlicht nichts.
- Geteilter Zugang (Gast oder Familie) über das Home-System: Der geteilte Teil ist optional. Schlägt er fehl, funktionieren die eigenen Geräte weiter, und es wird eine Informationsmeldung ohne Werte oder Kennungen protokolliert. Die Einrichtung mit einem Gastkonto wurde vom Betreuer auf einer laufenden Home-Assistant-Instanz geprüft; im Repository ist das nicht nachvollziehbar.
- Korrektur: Die Einrichtungsmeldung „keine Geräte gefunden“ sagt nicht mehr, dass Gastzugänge nicht unterstützt werden. Sie bittet, den Zugriff auf die Anlage zu prüfen.
- Korrektur: Die Reparatur für eine neue Anmeldung wird entfernt, wenn ihr Konfigurationseintrag entfernt wird.
- Robustheit: Unerwartete Antworten der Cloud (zum Beispiel eine Liste oder eine Zahl, wo ein Objekt erwartet wird) werden als API-Fehler behandelt und stoppen die Aktualisierung nicht mehr.
- Geteilter Zugang: Ein Ausfall wird einmal als Information protokolliert und nicht bei jeder Abfrage, und der geteilte Teil wird erst nach 10 Minuten erneut abgefragt. Die eigenen Geräte aktualisieren sich weiterhin alle 60 Sekunden.
- Schlägt die Detailabfrage eines Geräts fehl, behält es seine letzten Werte höchstens 120 Sekunden. Danach zeigen seine Entitäten „nicht verfügbar“ statt veralteter Werte.
- Akkuflüsse nach Richtung benannt und begründet. Die Ladeleistung (`outputPackPower`) ist gegen einen App-Wert bestätigt (11 W beim Laden) und stimmt mit externen Projekten überein. Die Entladeleistung (`packInputPower`) ist aus externen Projekten und einem gemessenen Entladeereignis abgeleitet, nicht mit der App verglichen. Die Akku-Leistung (Summe, positiv = Laden) bleibt eine Hypothese. Damit werden die früheren Aussagen zur Akkurichtung in 0.3.0b2 und 0.3.0b3 korrigiert. Das Laden aus PV-Überschuss oder aus dem Netz ist noch nicht geprüft.
- Die Entitätsnamen „Akku-Ladeleistung“, „Akku-Entladeleistung“ und „Ausgang zum Haus“ tragen keinen Marker „(unbestätigt)“, weil ihr Status verified bzw. derived ist.
- Status an die Belege angeglichen: Zählerwerte und Ladestand-Werte sind `derived`, weil dafür kein App-Abgleich dokumentiert ist. Die Akku-Temperatur ist `hypothesis` (Einheit ungeklärt) und bei Neuinstallationen standardmäßig deaktiviert. Die Ladeleistung bleibt `verified` (ein App-Abgleich).
- Korrektur: Die Energie des Tages (`todayEnergy`, Wh) ist nicht bestätigt (Hypothese) und standardmäßig deaktiviert. Der Status „verifiziert“ aus 0.3.0b3 war falsch: Die Tagesbilanz der App wurde nicht reproduziert.
- Modell: „SolarFlow 800 Pro2“, passend zum Gerätenamen in Home Assistant (vorher „SolarFlow 800 Pro“).
- Aus dem Entitätenregister entfernte Entitäten werden beim nächsten Update wieder angelegt, solange das Gerät ihren Wert liefert. Vorher kamen sie erst nach einem Neustart zurück.
- Die Sensor-Plattform setzt `PARALLEL_UPDATES = 0`.
- Geteilter Zugang: Die zuletzt erfolgreich abgerufene Liste der geteilten Geräte bleibt höchstens 3600 Sekunden erhalten (`SHARED_CACHE_MAX_S`). Während der Wartezeit von 10 Minuten wird der geteilte Teil nicht angefragt.
- Fehler sind pro Gerät isoliert: Ein API-Fehler oder unerwartete Daten für ein Gerät stoppen die Aktualisierung der anderen Geräte nicht.
- Eine abgelehnte Anmeldung stoppt den MQTT-Live-Feed.
- Abhängigkeit und Verbindung: neue Abhängigkeit `paho-mqtt` 2.1.0. Die Integration öffnet eine ausgehende TCP-Verbindung zum MQTT-Broker der Cloud auf Port 1883, ohne TLS. Die IoT-Klasse ist jetzt `cloud_push` (vorher `cloud_polling`).
- Dokumentation: Aussagen zur App-Sitzung und zu den Nutzungsbedingungen sind als Beobachtung bzw. als nicht geprüft gekennzeichnet. `info.md` enthält Sicherheitshinweise. Die Passwort-Regel in `CONTRIBUTING.de.md` stimmt mit dem Code überein.

## [0.4.1] - 2026-12-10

Installierbar über HACS, ohne Beta-Versionen zu aktivieren. Gleiche Funktionen wie 0.4.0-beta.1.

- Das Release wird als reguläres Release veröffentlicht, daher bietet HACS es standardmäßig an.
- Einrichtung mit geteiltem Zugang (Gast) live mit dem Gastkonto geprüft; der Eintrag des Hauptkontos wurde ersetzt.

## [0.4.0-beta.1] - unveröffentlicht

Gastzugang und Familienfreigabe, Schutz vor doppelten Geräten, eine Reparatur-Meldung bei nötiger Neuanmeldung, der vollständige Kontoname im Titel sowie Qualitätswerkzeuge für das Projekt.

- Geräte, die für ein Konto freigegeben sind, werden über die Anlage gefunden (Gast- und Familienzugang). Eigene und freigegebene Geräte werden über die Geräte-ID zusammengeführt.
- Wenn eine Neuanmeldung nötig ist, erscheint eine Reparatur-Meldung. Mit ihr startest du die Anmeldung.
- Ein Konto, dessen Geräte bereits über einen anderen Eintrag eingerichtet sind, wird mit einem klaren Hinweis abgelehnt.
- Der Eintragstitel zeigt den vollständigen Kontonamen. Bestehende Einträge werden beim nächsten Start aktualisiert.
- Projektqualität: Lint- und Format-Prüfung, Release-Workflow, Gemeinschaftsdokumente, Issue-Vorlagen.

## [0.3.0b3] - unveröffentlicht

- Korrektur: Die Richtung der Akkufelder ist nicht bestätigt. Die Vertauschung aus v0.3.0b2 ist zurückgenommen, beide Akkuflüsse heißen neutral (Fluss A, Fluss B). Entitäts-IDs unverändert.
- Korrektur: Die Netz-Entität heißt „AC-Gesamteingangsleistung“, wie in der App.
- Korrektur: Die Energie des Tages ist in Wh (gegen die App geprüft).
- Der Eintragstitel zeigt den vollständigen Kontonamen.

## [0.3.0b2] - unveröffentlicht

- Korrektur: Lade- und Entladeleistung des Akkus waren vertauscht. `outputPackPower` ist Laden, `packInputPower` Entladen. Die Akkuleistung ist positiv beim Laden. Entitäts-IDs unverändert, Namen angepasst.

## [0.3.0b1] - 2026-12-10

Vollständige Nutzung der SolarFlow-Cloud-Daten. Alle bisherigen Entitäten behalten ihre IDs.

- Neue Entitäten: Leistung PV3 und PV4 (die Cloud meldet vier PV-Eingänge, `pvNum` = 4), Anzahl PV-Eingänge, Akku-Lade- und Entladeleistung, AC-, DC- und Wechselrichter-Ausgangsleistung, zweite Off-Grid-Steckdose, maximale Lade- und Entladeleistung, Energie des Tages, verbleibende Ausgangszeit, Akkuspannung, höchste und niedrigste Zellspannung, Akku-Firmware sowie Zustands- und Fehlercodes.
- Jedes Feld der SolarFlow-Antwort ist entweder zugeordnet oder mit Begründung in `mapping.py` aufgeführt. Ein Test erzwingt das, neue Cloud-Felder fallen also auf.
- Dokumentiert in `docs/entity-catalog.de.md`.

## [0.2.0b1] - 2026-12-10

Umbau nach aktuellen Home-Assistant-Standards.

- Der Client nutzt die gemeinsame aiohttp-Sitzung von Home Assistant mit einer Zeitgrenze pro Anfrage. Das behebt das Hängen der Einrichtung bei Namensauflösung oder Netzwerk.
- Einrichtung, erneute Anmeldung und Neukonfiguration (Einstellungen, Geräte und Dienste, Zendure Cloud, Neu konfigurieren) mit klaren Fehlermeldungen.
- Geräte erscheinen im Geräteregister mit ihrem Modell. Entitäten nutzen Übersetzungsschlüssel und Entitätskategorien. Neue Geräte werden während des Betriebs ergänzt.
- Diagnose-Download mit geschwärzten Zugangsdaten und Gerätekennungen.
- Eindeutige IDs sind jetzt geräte-basiert. Entitäten aus früheren Vorab-Versionen werden nicht übernommen; richte die Integration neu ein, falls du 0.1.0b1 getestet hast.

- Lizenz: Apache License 2.0 (`LICENSE`), mit Haftungs- und Markenhinweis in der README.
- Marken-Symbol: eigenes, neutrales Blitz-Symbol in `custom_components/zendure_cloud/brand/` (kein Herstellerlogo).
- Anmeldung bei der Einrichtung und Abfrage brechen nach einer Zeitgrenze ab (65 s Einrichtung, 30 s je Anfrage), statt unbegrenzt zu warten. Die Einrichtung meldet „Zendure-Cloud nicht erreichbar“, der Log nennt die Stufe, die hängen blieb.

## [0.1.0b1] - 2026-12-10

Erste Beta.

- Einrichtung über den Config-Flow: Konto, Passwort und öffentlicher App-Schlüssel. Prüft vor dem Speichern Schlüssel, Anmeldung und Geräteliste.
- Neuanmeldung, wenn sich das Passwort ändert.
- Gerätesuche für Smart Meter D0 und SolarFlow 800 Pro.
- 21 Sensoren mit dem Attribut `evidence_status` (`verified`, `derived`, `hypothesis`). Nicht bestätigte Leistungsflüsse sind standardmäßig deaktiviert.
- Abfrage alle 60 Sekunden mit einer Sitzung pro Konto.
- Nur lesend: keine Schreib- oder Steuerungsanfragen.
- Tests: Client-Bibliothek (Kryptografie, Mapping, Fehlerpfade der API, MQTT-Parser) und Integrationstests für Home Assistant (Config-Flow, Einrichtung, deaktivierte Hypothesen, Neuanmeldung).
- Bekannte Grenzen: Der Tagesreset der Tageszähler des Zählers ist noch nicht beobachtet. PV-, Akku-, Netz- und Hauswerte sind nicht bestätigt.
