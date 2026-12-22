[English](README.md) · [Français](README.fr.md) · [Español](README.es.md)

# Zendure Cloud (nur lesend) — Home Assistant

[![HACS](https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge)](https://github.com/hacs/default)
[![GitHub Release](https://img.shields.io/github/v/release/Ebenhoeh80/zendure_cloud?style=for-the-badge&color=blue)](https://github.com/Ebenhoeh80/zendure_cloud/releases)
[![Tests](https://github.com/Ebenhoeh80/zendure_cloud/actions/workflows/tests.yml/badge.svg)](https://github.com/Ebenhoeh80/zendure_cloud/actions/workflows/tests.yml)
[![Lizenz: Apache-2.0](https://img.shields.io/badge/Lizenz-Apache%202.0-green.svg?style=for-the-badge)](LICENSE)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2026.10+-41BDF5.svg?logo=home-assistant&logoColor=white)](https://www.home-assistant.io)

Eine nur lesende Home-Assistant-Integration, die Messwerte der Zendure-**Cloud** für Dashboards, Verlauf und Automationen bereitstellt.
Sie nutzt Cloud-Abfragen und MQTT-Livewerte — kein lokales Geräteprotokoll und keine Steuerung.

**Release-Status:** `1.0.3` ist das Kandidaten-Release für den stabilen rein lesenden Betrieb. Aktueller Stand und der Unterschied zu diesem lokalen Checkout stehen im [1.0.2-Release-Status](docs/RELEASE_STATUS_1_0_2.de.md); die datierte 1.0.1-Evidenz bleibt in der [1.0-Release-Reifeprüfung](docs/1.0_RELEASE_READINESS.de.md).

**Stabiles Rein-Lese-Release.** Die Cloud-Schnittstelle ist nicht offiziell dokumentiert. Release 1.0.2 steht in [`manifest.json`](custom_components/zendure_cloud/manifest.json); die Domain lautet `zendure_cloud`. Lizenz: Apache License 2.0. Keine Zugehörigkeit zu Zendure.

---

## Schnellstart

1. Zendure Cloud über den [direkten HACS-Link](https://my.home-assistant.io/redirect/hacs_repository/?owner=Ebenhoeh80&repository=zendure_cloud&category=integration) öffnen oder im HACS-Marketplace nach **Zendure Cloud (read-only)** suchen. Bis die Aufnahme in den Standardkatalog abgeschlossen ist, `Ebenhoeh80/zendure_cloud` als benutzerdefiniertes Repository der Kategorie **Integration** hinzufügen.
2. **Zendure Cloud (nur lesend)** installieren und Home Assistant neu starten.
3. Unter **Einstellungen > Geräte & Dienste** die Integration **Hinzufügen** wählen und nach `Zendure Cloud (read-only)` suchen.
4. Zendure-Konto und Passwort eintragen. Die Integration ist nur lesend: Sie sendet keine Gerätebefehle und veröffentlicht keine MQTT-Nachrichten.

> **Vor der Einrichtung:** Das Kontopasswort wird lokal im Home-Assistant-Konfigurationseintrag gespeichert. Die Cloud wird abgefragt und für Livewerte zusätzlich eine MQTT-Brokerverbindung verwendet. Kein Wert ist für Abrechnung oder Geräteentscheidung geeignet, solange er nicht kalibriert und unabhängig geprüft ist.

## Funktionen

- **Nur lesende Cloud-Integration** — keine Einstellungsänderungen und keine Gerätebefehle.
- **Cloud-Abfrage plus MQTT-Livewerte** — standardmäßig alle 60 Sekunden, mit MQTT-Aktualisierung dazwischen, sofern der Broker erreichbar ist.
- **Batterypack-Einzelwerte** — SOC, Leistung, Strom, Zustand und Heizzustand je gemeldetem Pack (Packs 1–8); keine Pack-Seriennummern werden angezeigt.
- **HEMS-Status** — je SolarFlow ein Binärsensor für einen frischen `properties/energy`-MQTT-Heartbeat innerhalb von 60 Sekunden.
- **Eigene und freigegebene Geräte** — Hauptkonto sowie Gast- oder Familienfreigaben.
- **Evidenzstatus** — jeder Sensor enthält `evidence_status`: `verified`, `derived` oder `hypothesis`.
- **Hypothesen standardmäßig deaktiviert** — unbestätigte Felder werden angelegt, bleiben aber deaktiviert.
- **Diagnose und Neu-Konfiguration** — Reparatur, Abfrageintervall, Kontodaten und geschwärzte Diagnosedaten.

## Unterstützte Geräte

| Gerät | Produkttyp | Status |
|---|---:|---|
| Smart Meter D0 | 25 | Unterstützt |
| SolarFlow 800 Pro2 | 22 | Unterstützt |
| Andere Zendure-Geräte | — | Nicht unterstützt |

Siehe [docs/entity-catalog.de.md](docs/entity-catalog.de.md) für Feldzuordnung und Evidenzstatus.

## Unterstützte Funktionen

- Leistung, Energie, Akku- und PV-Entitäten lesen.
- Livewerte des Smart Meter und MQTT-Werte des SolarFlow verfolgen.
- Entitäten in Dashboards, Verlauf, Energie-Dashboard und nur lesenden Automationen verwenden.
- Abfrageintervall und Kontozugang neu konfigurieren.

Ein lokales Protokoll, Cloud-Schreibzugriffe, MQTT-Veröffentlichungen oder Gerätesteuerung werden nicht unterstützt.

## Datenaktualisierung / Abfrage

- **Abfrage:** standardmäßig alle 60 Sekunden; 10 bis 300 Sekunden einstellbar.
- **MQTT:** Livewerte werden 120 Sekunden nach Eingang verwendet; danach gilt wieder Abfrage oder „nicht verfügbar“, je nach Entität.
- Kürzere Intervalle erhöhen die Cloud-Anfragelast.

## Anwendungsfälle

- Akku-Ladestand und Akku-/PV-Leistung überwachen.
- Smart-Meter-Leistung und Energie über die Zeit verfolgen.
- Bei niedrigem Ladestand oder auffälligen Änderungen benachrichtigen.
- Geeignete, nur lesende Messwerte in Home-Assistant-Dashboards und das Energie-Dashboard übernehmen.

## Bekannte Hinweise und Grenzen

- Die Zendure-Schnittstellen sind undokumentiert und können sich ändern.
- Werte sind nicht kalibriert und nicht für Abrechnung geeignet.
- Kein lokaler Gerätzugriff.
- App-Sitzungen und Kontofreigaben können die Anmeldung beeinflussen; siehe **Konten und die Zendure-App**.
- Wenn **Zum HEMS hinzufügen** in der Zendure-App deaktiviert ist, können Konto-/Gerätelisten den SolarFlow vorübergehend nicht auflisten. Bestehende Einträge im Home-Assistant-Geräteregister bleiben erhalten und der rein lesende Detail-Endpunkt wird direkt abgefragt, solange dieser Zugriff weiterhin funktioniert.
- Das MQTT-Verhalten ist in **Sicherheit und Datenschutz** beschrieben.

---

## Voraussetzungen

- Ein Zendure-Konto: das Hauptkonto, dem die Anlage gehört, oder ein Gastkonto, dem die Anlage freigegeben ist.
- Der öffentliche RSA-Schlüssel aus dem Protokoll der Zendure-Android-App ist in dieser Integration enthalten und im Quellcode sowie ZIP sichtbar. Er ist kein Kontozugang. Der Schlüssel stammt aus Protokollversion 7.2.0; andere Plattform- oder Regionsvarianten wurden nicht unabhängig geprüft. Bei einer serverseitigen Rotation oder Protokolländerung muss die Integration aktualisiert werden.
- Home Assistant 2026.10.0 oder neuer, wie in [`hacs.json`](hacs.json) angegeben.

## Installation

### HACS (Marketplace)

[Zendure Cloud in HACS öffnen](https://my.home-assistant.io/redirect/hacs_repository/?owner=Ebenhoeh80&repository=zendure_cloud&category=integration), dann **Zendure Cloud (read-only)** installieren und Home Assistant neu starten.

Bis das Repository im Standardkatalog von HACS/Marketplace aufgeführt wird:

1. In HACS das Menü öffnen, **Benutzerdefinierte Repositories** wählen und `Ebenhoeh80/zendure_cloud` als Kategorie **Integration** hinzufügen.
2. **Zendure Cloud (read-only)** installieren und Home Assistant neu starten.

### Manuell

1. Kopiere `custom_components/zendure_cloud/` in den Ordner `custom_components` deiner Home-Assistant-Konfiguration.
2. Home Assistant neu starten.

## Einrichtung

1. Einstellungen, Geräte und Dienste, **Integration hinzufügen**, nach „Zendure Cloud (read-only)“ suchen.
2. Konto und Passwort eintragen; ein App-Schlüsselfeld wird nicht angezeigt.
3. Vor dem Speichern prüft die Integration die Anmeldung mit dem eingebetteten App-Schlüssel und die Geräteliste.

**Gastkonto.** Die Anlage muss dem Gastkonto freigegeben sein. Das Gastkonto sieht dann dieselben Geräte wie das Hauptkonto.

**Ein Eintrag je Geräteset.** Ein zweiter Eintrag für dieselben Geräte wird abgelehnt. Verwende den vorhandenen Eintrag oder entferne ihn zuerst.

**Anmeldedaten ändern.** Einstellungen, Geräte und Dienste, Zendure Cloud, die drei Punkte, **Neu konfigurieren**. Der eingebettete öffentliche Schlüssel wird weiterverwendet; änderbar sind nur Konto und Passwort.

**Erneut anmelden.** Lehnt die Cloud das gespeicherte Passwort ab, legt Home Assistant die Reparatur „Zendure-Anmeldung erforderlich“ an und fragt erneut nach dem Passwort. Öffne die Reparatur und melde dich erneut an. Die Reparatur verschwindet nach erfolgreicher Anmeldung.

## Abfrage-Intervall

Die Integration fragt die Zendure-Cloud in einem festen Intervall ab. Zum Ändern öffne **Einstellungen > Geräte & Dienste > Zendure Cloud (read-only) > Konfigurieren** und stelle das Feld **Abfrage-Intervall** ein.

- **Standard:** 60 Sekunden. **Bereich:** 10 bis 300 Sekunden.
- **Last für die Cloud.** Ein kürzeres Intervall sendet mehr Anfragen an die Zendure-Cloud. Behalte den Standard, solange du keine schnelleren Aktualisierungen brauchst.

## Konten und die Zendure-App

Bitte lies das, bevor du die Integration einrichtest. Es erklärt, was mit der Zendure-App auf deinem Smartphone passiert.

### Was wir beobachtet haben

- **Eine Anmeldung zur Zeit.** In unseren Tests hat die Anmeldung eines Zendure-Kontos mit der Integration **die Zendure-App abgemeldet**, die auf dem Smartphone mit demselben Konto arbeitete. Danach musst du dich in der App erneut anmelden.
- **Warum das wichtig ist.** Die Integration meldet sich einmal beim Start an und erneut nur dann, wenn die Cloud die Sitzung nicht mehr annimmt, zum Beispiel nach einer Passwortänderung. Jede weitere Aktualisierung nutzt dieselbe Sitzung. Die Abmeldung der App passiert also bei der Einrichtung und bei jeder neuen Anmeldung, nicht jede Minute.
- **Nicht von diesem Projekt geprüft:** ob Zendure in allen Fällen nur eine Sitzung pro Konto erlaubt. Wir berichten nur, was wir beobachtet haben.

### Option 1: dein Hauptkonto verwenden

Das ist die einfachste Einrichtung. Trage in der Integration das Hauptkonto ein.

- Die Integration sieht deine Anlage und alle Geräte.
- Jedes Mal, wenn sich die Integration anmeldet, wird die Zendure-App auf deinem Smartphone abgemeldet. Melde dich danach in der App wieder an.

Diese Option eignet sich, wenn dich eine gelegentliche erneute Anmeldung in der App nicht stört.

### Option 2: ein zweites Konto mit geteiltem Zugriff (empfohlene Idee)

Die Idee: Die Integration verwendet ein **zweites Zendure-Konto**, und dein Hauptkonto teilt die Anlage mit diesem Konto. Du nutzt die App weiter mit deinem Hauptkonto, und die Integration nutzt das zweite Konto.

Schritte (die genauen Menünamen hängen von der App-Version ab, suche in der App nach „Teilen“ oder „Familie“):

1. **Zweites Konto anlegen.** Verwende eine zweite E-Mail-Adresse. Ein Alias deiner eigenen Adresse (zum Beispiel `du+zendure@example.com`) funktioniert oft, wenn dein Mail-Anbieter das unterstützt.
2. **Anlage teilen.** Melde dich in der Zendure-App mit dem **Hauptkonto** an, öffne die Anlage und teile sie mit dem zweiten Konto. Die App nennt das je nach Version Familienzugang oder Gastzugang.
3. **Freigabe prüfen.** Melde dich einmal mit dem zweiten Konto in der Zendure-App an und prüfe, dass dieselben Geräte sichtbar sind. Danach kannst du dich mit dem zweiten Konto wieder abmelden.
4. **Integration mit dem zweiten Konto einrichten.** Trage nur das zweite Konto und das Passwort ein; der eingebettete App-Schlüssel wird automatisch verwendet.

Das bringt dir:

- Dein Hauptkonto bleibt auf dem Smartphone angemeldet. Die Integration meldet sich nicht beim Hauptkonto an.
- Das zweite Konto wird nur von Home Assistant genutzt. Wenn sich die Integration dort anmeldet, betrifft das nur die App-Sitzung des zweiten Kontos.
- Die Integration liest nur Daten. Sie ändert nie deine Anlage.

Das solltest du wissen, bevor du dich darauf verlässt:

- **Auf dem Smartphone noch nicht geprüft:** ob deine Hauptkonto-App angemeldet bleibt, während die Integration das zweite Konto nutzt. Prüfe das einmal nach der Einrichtung und melde ein abweichendes Ergebnis als Issue.
- **Der Zugriff gilt für das zweite Konto.** Wer das Passwort des zweiten Kontos kennt, kann die geteilte Anlage sehen. Verwende dafür ein starkes, eigenes Passwort.
- **Du kannst die Freigabe jederzeit entziehen** in der Zendure-App. Die Integration verliert dann den Zugriff auf die Geräte.
- **Die Freigabe richtet der Besitzer ein.** Das zweite Konto kann die Anlage nicht selbst mit sich teilen.

Wenn die Freigabe für deine Anlage oder deine App-Version nicht möglich ist, nimm Option 1.

### Zusammenfassung

| Einrichtung | Smartphone-App | Was du tust |
| :--- | :--- | :--- |
| Hauptkonto | Wird abgemeldet, wenn sich die Integration anmeldet | Nach der Einrichtung und nach einer neuen Anmeldung in der App wieder anmelden |
| Zweites Konto mit geteiltem Zugriff | Hauptkonto bleibt angemeldet (noch zu prüfen) | Freigabe einmal einrichten, dann die Integration mit dem zweiten Konto nutzen |

## Entitäten

Die Entitätennamen stammen aus den Übersetzungen der Integration. Die vollständige Liste steht in [docs/entity-catalog.de.md](docs/entity-catalog.de.md).

| Gruppe | Beispiele | Status | Standardmäßig aktiv |
|---|---|---|---|
| Smart Meter D0 | Gesamtleistung, Leistung je Phase (1 bis 3), Gesamtenergie, Gesamteinspeisung, Verbrauch heute, Einspeisung heute | `derived` | ja |
| SolarFlow-Akku | Ladestand, Mindest- und Ziel-Ladestand, Akku-Spannung, Zellspannungen, Lade- und Entladeleistung, Energiesummen Laden und Entladen (berechnet), Firmware | `verified`, `derived` | ja |
| SolarFlow-Ausgang und Grenzen | AC-Eingangsleistung, Ausgangsgrenze, maximale Wechselrichterleistung, Anzahl PV-Eingänge | `derived` | ja |
| SolarFlow, verifiziert oder abgeleitet | Ausgang zum Haus (`verified`), Off-Grid-Steckdose (`derived`, Leistungsvergleich offen), PV-Gesamtleistung, PV-Eingänge 1 und 3 (`verified`), PV-Eingänge 2 und 4 (`derived`, nur 0 W) | `verified`, `derived` | ja |
| SolarFlow, PV-Energie gesamt | PV-Energie gesamt (berechnet): Summe der vier PV-Eingänge | `derived` | ja |
| SolarFlow, nicht bestätigt | Akku-Leistung (Summe), AC- und DC-Ausgang, verbleibende Ausgangszeit, Energie heute (Wh), Zustandscodes | `hypothesis` | nein |
| SolarFlow-HEMS-Status | Binärsensor `sf_hems_active` je SolarFlow; an bedeutet, dass innerhalb von 60 Sekunden ein `properties/energy`-MQTT-Heartbeat eingetroffen ist | `derived` | ja |
| Live-Werte über MQTT | Smart-Meter-Werte aktualisieren die bestehenden Entitäten. Ausgangs- und Ladeleistung des SolarFlow sind zwei neue Entitäten. | `derived` (Zähler); `hypothesis` (SolarFlow) | ja (Zähler); nein (SolarFlow) |

Die PV-Gesamtleistung (`solarInputPower`, `sf_pv_power_w`) ist anhand eines ungefähr zeitgleichen Vergleichs am 2026-12-11 gegen 09:15 verifiziert: Die App zeigte 266 W, die direkte Home-Assistant-Entität 270 W (Recorder um 09:15:10). Bei Neuinstallationen ist sie standardmäßig aktiv; bestehende Registereinträge behalten ihre Einstellung. Das bestätigt weder die berechnete PV-Energie noch löst es die frühere 11-W-Abweichung zu den Kanälen auf.

Der Ausgang zum Haus (`outputHomePower`, `sf_home_power_w`) ist anhand eines ungefähr zeitgleichen Vergleichs am 2026-12-11 gegen 09:15 verifiziert: App 202 W, direkte Home-Assistant-Entität 203 W. Er ist nicht der Gesamtverbrauch oder die Akkuleistung allein und bestätigt nicht die Richtung von Netzbezug und Einspeisung.

Der SolarFlow-AC-Eingang (`gridInputPower`, `sf_grid_input_w`) ist aus einer natürlichen Ladephase am 2026-12-11 gegen 16:38:20 `derived` (abgeleitet): 1000 W gegenüber ca. 999,7 W an einer Messsteckdose. Kein App-Vergleich und keine Bestätigung weiterer Betriebsarten; die Steckdose zeigt in beiden Richtungen positive Werte. Es ist nicht Netzeinspeisung oder gesamter Hausnetzbezug. Bei Neuinstallationen standardmäßig aktiv; bestehende Registereinträge behalten ihre Einstellung.

Die beiden MQTT-Entitäten des SolarFlow erscheinen erst nach der ersten Live-Meldung. Siehe [Datenquellen und Aktualität](#datenquellen-und-aktualität).

## Energie-Dashboard

Die Integration liefert zwei berechnete Akku-Summen für das Energie-Dashboard von Home Assistant:

- **Akku geladen gesamt (berechnet):** Energie, die in den Akku geflossen ist.
- **Akku entladen gesamt (berechnet):** Energie, die aus dem Akku abgeflossen ist.

Trage sie im Akku-Bereich des Energie-Dashboards ein: die Summe „geladen“ als Energie in den Akku, die Summe „entladen“ als Energie aus dem Akku.

- Die Werte sind **berechnet** aus der Akku-Leistung. Sie sind Schätzungen, keine Zählerstände. Vergleiche sie mit der Zendure-App, bevor du dich auf sie verlässt.
- Die PV-Energie gesamt (berechnet) ist die Summe der vier PV-Eingänge und wird auf dieselbe Weise integriert. Sie ist `derived` und bei neuen Installationen standardmäßig aktiviert. Im Energie-Dashboard kannst du sie als Solarquelle wählen; wähle sie über den Anzeigenamen, nicht über die Entitäts-ID. Bei bestehenden Installationen behält die Entität ihren aktuellen Aktivierungszustand. Der Wert ist eine Schätzung; er wird noch nicht mit den Tagessummen der App verglichen.
- **Bestehende Installationen:** Hilfssensoren, die du bisher für die Akku-Summen angelegt hast, werden nicht mehr benötigt. Prüfe zuerst die neuen Sensoren gegen die App und entferne die Hilfssensoren danach, wenn du sie nicht mehr brauchst.
- **Smart-Meter-D0-Netzquellen:** Verwende `meter_energy_today_kwh` für Netzbezug und `meter_export_today_kwh` für Einspeisung in zeitraumbezogenen Energie-Dashboard-Ansichten. Wähle sie über den übersetzten Anzeigenamen; bestehende Installationen können einen anderen Entitätsnamespace verwenden.

| Sensor | Bedeutung | Verwendung im Energie-Dashboard |
|---|---|---|
| `meter_energy_today_kwh` | Heute aus dem Netz bezogene Energie | Für den heutigen Netzbezug |
| `meter_export_today_kwh` | Heute ins Netz eingespeiste Energie | Für die heutige Einspeisung |
| `meter_energy_total_kwh` | Kumulierter Lebensdauer-Zähler für Netzbezug | Diagnose und Langzeithistorie, kein Periodenwert |
| `meter_export_total_kwh` | Kumulierter Lebensdauer-Zähler für Einspeisung | Diagnose und Langzeithistorie, kein Periodenwert |

Ein Wert wie `19859 kWh` ist ein kumulierter Zählerstand und entspricht `19,859 MWh` seit der Zählerbasis. Er ist kein Tages- oder Jahresverbrauch. Verwende für Periodenansichten nicht die kumulierten Zähler als Netzbezug/-einspeisung. Beide Tageswerte verwenden `TOTAL` mit UTC-Midnight-`last_reset` (01:00 CET / 02:00 CEST), damit der 1-Uhr-Reset als Reset statt als negativer Energiezuwachs behandelt wird. Die Einspeisung heute ist noch nicht vollständig gegen die Zendure-App bestätigt. Bereits gespeicherte negative Langzeitwerte werden nicht rückwirkend umgeschrieben.

## Evidenzstatus

Öffentliche Aussagen verwenden folgende Einordnung:

- **verified** — wiederholt oder unabhängig geprüftes Verhalten;
- **measured** — Live-Messung mit Datum, Quelle oder Testumgebung;
- **derived** — aus beobachteten Werten berechnet oder abgeleitet;
- **hypothesis** — plausibel, aber noch nicht bestätigt;
- **unknown** — keine Evidenz; kein Hinweis auf Implementierungs- oder Support-Sicherheit.

Live-, Unit-Test-, Mock- und Hardware-Evidenz bleiben getrennt. Einzelbeispiele und offene Vergleiche stehen im [Entitätenkatalog](docs/entity-catalog.de.md) und in den [Erkenntnissen](docs/FINDINGS.de.md). Ein App-Vergleich macht nicht automatisch die gesamte Produktlinie oder jeden Betriebsmodus verifiziert.

## Datenquellen und Aktualität

- **Abfrage der Cloud.** Im Abfrage-Intervall (standardmäßig 60 Sekunden, siehe Abschnitt Abfrage-Intervall), mit einer Sitzung pro Konto. Neu angemeldet wird nur, wenn die Cloud die Sitzung ablehnt.
- **Live-Werte über MQTT.** Nach der Anmeldung verbindet sich die Integration mit dem MQTT-Broker der Cloud, sofern die Anmeldeantwort die Broker-Daten enthält. Sie abonniert die Meldungen von Smart Meter und SolarFlow. Sie abonniert nur und veröffentlicht nichts.
- Live-Werte aktualisieren die Entitäten zwischen zwei Abfragen. Ein Live-Wert, der älter als 120 Sekunden ist, wird nicht mehr verwendet. Entitäten, die auch aus der Abfrage kommen, zeigen dann wieder den Abfragewert. Die beiden reinen MQTT-Entitäten des SolarFlow haben keinen Abfragewert und zeigen stattdessen „nicht verfügbar“. Schlägt die Detailabfrage eines Geräts fehl, bleiben seine letzten Werte höchstens 120 Sekunden; danach zeigen seine Entitäten „nicht verfügbar“.

- Ohne Broker-Daten in der Anmeldeantwort oder wenn der Broker die Verbindung ablehnt, läuft nur die Abfrage. Die MQTT-Verbindung baut sich automatisch wieder auf, mit Wartezeiten von bis zu 5 Minuten.
- Die Einrichtung ist insgesamt auf 65 Sekunden begrenzt. Jede Anfrage an die Cloud ist auf 30 Sekunden begrenzt.

## Sicherheit und Datenschutz

- **Im Klartext gespeichert.** Das Konto-Passwort liegt im Klartext im Home-Assistant-Konfigurationseintrag. Die Ablage ist lokal, aber nicht verschlüsselt. Wer Zugriff auf deine Home-Assistant-Konfiguration oder auf ein Backup hat, kann es lesen. Der öffentliche App-Schlüssel ist im Quellcode enthalten und kein Kontozugang; bei Version-1-Einträgen wird eine doppelte Kopie entfernt, wenn sie dem eingebetteten Schlüssel entspricht. Abweichende benutzerdefinierte Alt-Schlüssel bleiben aus Kompatibilitätsgründen erhalten.
- **MQTT-Transport ist konfigurierbar.** Klartext-TCP auf Port 1883 bleibt der Kompatibilitätsstandard. Ein optionaler TLS-Modus auf Port 8883 prüft die Positivliste der Zendure-MQTT-Hosts, die eingebettete EMQ-RootCA, Leaf-/Issuer-Gültigkeit und RSA-Signaturen. Der Live-Broker verwendet eine private RootCA und keinen öffentlichen DNS-SAN; deshalb wird der öffentliche Hostnamenabgleich nach dem separaten Host-/Ketten-Preflight absichtlich deaktiviert. Die Paho-Verbindung verlangt weiterhin eine von der eingebetteten RootCA signierte Zertifikatskette. Broker-Credentials und Sitzungstoken werden weder in Logs noch Diagnostics ausgegeben.
- **Protokoll.** Die Integration schreibt weder Passwort noch Token in das Home-Assistant-Protokoll.
- **Diagnose.** Der Diagnose-Download schwärzt das Konto, das Passwort, den App-Schlüssel sowie die Kennung und den Titel des Eintrags. Geräte erscheinen nur als `device_1`, `device_2` usw., ohne Geräte-IDs und Namen.
- **Keine Befehle, nichts veröffentlicht.** Die Integration sendet nur Leseanfragen an die Cloud. Sie veröffentlicht nichts am MQTT-Broker.

## Einschränkungen und Risiken

- **Nicht dokumentierte Schnittstellen.** Zendure dokumentiert die Schnittstellen der Cloud nicht. Sie können sich ohne Ankündigung ändern. Dann funktioniert die Integration nicht mehr.
- **Signatur aus der App.** Die Anfragesignatur stammt aus der Zendure-App. Eine Änderung auf Serverseite bricht die Integration.
- **Eine Sitzung pro Konto.** In unseren Tests meldete die Anmeldung hier die Zendure-App auf deinem Smartphone ab. Dort danach erneut anmelden.
- **Nutzungsbedingungen.** Das Projekt prüft nicht, ob die Nutzungsbedingungen von Zendure automatisierte Zugriffe erlauben. Du entscheidest selbst, ob du die Integration nutzt.
- **Kein lokaler Zugriff.** Die Integration spricht ausschließlich die Zendure-Cloud an. Sie greift nicht auf die Geräte in deinem Netzwerk zu.
- **Nicht kalibriert.** Die Werte sind nicht kalibriert. Nicht zur Abrechnung verwenden.
- **Nicht bestätigt:**
  - die Richtung der Akkuflüsse. Der Ladefluss stimmte einmal mit der App überein (11 W beim Laden). Laden aus PV-Überschuss ist nicht geprüft; eine natürliche AC-Ladephase wurde ohne App-Vergleich beobachtet. Der Entladefluss ist aus externen Quellen und einem gemessenen Ereignis abgeleitet und nicht mit der App verglichen,
  - die Akku-Leistung (Summe, positiv = Laden) und die Live-Werte für Ausgangs- und Ladeleistung; sie sind noch Hypothesen,
  - die Energie heute in Wh: Die Tagesbilanz der App wurde nicht reproduziert,
  - die Zuordnung der PV-Kanäle,
  - der Tagesreset der Zählerwerte,
  - die Einheiten einzelner Felder,
  - die Bedeutung der Zustandscodes (`packState`, `gridState`, `faultLevel`).

## Beispiele

Eine Benachrichtigung, wenn der Akku fünf Minuten lang unter 20 % bleibt. Die Automation sendet nur eine Nachricht. Sie steuert kein Gerät.

```yaml
alias: SolarFlow-Akku niedrig
description: Benachrichtigung, wenn der Ladestand des Akkus länger als fünf Minuten unter 20 % bleibt. Die Automation sendet nur eine Nachricht.
triggers:
  - trigger: numeric_state
    entity_id: sensor.solarflow_800_pro2_akku_ladestand
    below: 20
    for: "00:05:00"
actions:
  - action: notify.mobile_app_your_phone  # durch deinen Benachrichtigungsdienst ersetzen
    data:
      message: "Der Akku des SolarFlow liegt unter 20 %."
```

Die Entitäts-ID hängt von deinem Gerätenamen und der Sprache von Home Assistant ab. Prüfe sie unter Einstellungen > Geräte & Dienste > Entitäten, bevor du das Beispiel verwendest.

## Entfernen

1. Öffne **Einstellungen > Geräte & Dienste**, öffne **Zendure Cloud (read-only)**, öffne das Menü mit den drei Punkten und wähle **Löschen**.
2. Optional: Entferne die Integration in HACS über das Menü mit den drei Punkten. Bei manueller Installation lösche den Ordner `custom_components/zendure_cloud/` aus deiner Home-Assistant-Konfiguration.
3. Starte Home Assistant neu.

- Das Löschen des Eintrags entfernt den Zugriff der Integration auf die Zendure-Cloud. Die Zendure-App und deine Anlage werden nicht verändert, weil die Integration nur Daten liest.
- Nach dem Löschen erscheinen die Entitäten dieser Integration nicht mehr im Entitätenregister.

## Fehlersuche

| Was du siehst | Was zu tun ist |
|---|---|
| „Diese Geräte sind bereits über einen anderen Eintrag eingerichtet.“ | Verwende diesen Eintrag oder entferne ihn zuerst. |
| Reparatur „Zendure-Anmeldung erforderlich“ | Öffne die Reparatur und melde dich erneut an. Die Reparatur verschwindet nach erfolgreicher Anmeldung. |
| „Die Zendure-Cloud hat nicht rechtzeitig geantwortet.“ | Prüfe, ob dein Home-Assistant-System Internetzugang hat und `app.zendure.tech` auflösen kann. Dann erneut versuchen. |
| „Die Anmeldung wurde abgelehnt. Prüfe Konto und Passwort.“ | Verwende dieselben Anmeldedaten wie in der Zendure-App. |
| „Der eingebettete Zendure-App-Schlüssel ist ungültig.“ | Aktualisiere die Integration. Bleibt der Fehler bestehen, melde ihn mit geschwärzter Diagnose. |
| „Für dieses Konto wurden keine Geräte gefunden.“ | Prüfe, ob die Geräte in der Zendure-App diesem Konto zugeordnet sind. Ein Gastkonto braucht eine Freigabe der Anlage. |
| „Diese Anmeldung gehört zu einem anderen Zendure-Konto als das eingerichtete.“ | Verwende das ursprüngliche Konto, oder entferne diesen Eintrag und richte das andere Konto ein. |
| Entitäten zeigen „nicht verfügbar“ | Lade die Diagnose herunter (Menü des Eintrags, Diagnose herunterladen). Sie zeigt die letzten Werte und den Status jedes Werts, ohne Anmeldedaten. |

## Dokumentation

Beginne mit dem [Dokumentationsindex](docs/README.md), danach:

- [Entwicklungsnotizen](docs/ENGINEERING.de.md): Aufbau, Fehlerfälle und Qualitätsprüfungen.
- [API-Notizen](docs/API.de.md): die Cloud-Schnittstellen, die die Integration nur lesend nutzt.
- [Erkenntnisse](docs/FINDINGS.de.md): welche Cloud-Felder bestätigt, abgeleitet oder offen sind, mit Belegen.
- [Entitätenübersicht](docs/entity-catalog.de.md): welches Cloud-Feld zu welcher Entität wird und warum andere nicht.
- [Freigabe](RELEASING.de.md): Schritte zur Freigabe.
- [Nächste Schritte](docs/NEXT_STEPS.de.md): priorisierte Arbeit und öffentliche Schreibfreigaben.
- [Gold-Standard-Umsetzungsplan](GOLD_STANDARD_PLAN.de.md): evidenzbasierter lokaler Plan und Freigabegates.
- [Lese-/Steuerungsumfang](docs/CONTROL_SCOPE.de.md): rein lesender D0-Umfang und HEMS-bewusste SolarFlow-Schreibprüfung.
- [Roadmap](docs/roadmap.de.md): geplante Arbeiten.

## Entwicklung

```
pip install -r requirements-test.txt
python -m pytest
python -m ruff check custom_components tests tests_ha
python -m ruff format --check custom_components tests tests_ha
```

### WSL-Testumgebung

Unter Windows die Prüfungen in WSL ausführen:

```
wsl -e bash /mnt/c/Users/ebenh/OneDrive/Coding/zendure_cloud/tools/wsl_setup.sh
wsl -e bash /mnt/c/Users/ebenh/OneDrive/Coding/zendure_cloud/tools/wsl_test.sh
```

Das Setup-Skript erstellt eine getrennte virtuelle Umgebung unter `~/.venv-zendure`; es verändert weder die Windows-Pythonumgebung noch Gerätedaten oder Zugangsdaten.

- Die Tests in `tests/` laufen ohne Home Assistant.
- Die Tests in `tests_ha/` nutzen das Testwerkzeug von Home Assistant. Es braucht Linux (es nutzt `fcntl`).
- Änderungen stehen in [CHANGELOG.de.md](CHANGELOG.de.md). Die Schritte zur Freigabe stehen in [RELEASING.de.md](RELEASING.de.md). Geplante Arbeiten stehen in [docs/roadmap.de.md](docs/roadmap.de.md).

## Mitwirken, Sicherheit und Support

- Mitwirken: [CONTRIBUTING.de.md](CONTRIBUTING.de.md)
- Sicherheitslücken: bitte vertraulich melden, siehe [SECURITY.de.md](SECURITY.de.md)
- Support: [SUPPORT.de.md](SUPPORT.de.md)
- Verhaltenskodex: [CODE_OF_CONDUCT.de.md](CODE_OF_CONDUCT.de.md)

## Lizenz

Apache License 2.0. Siehe [LICENSE](LICENSE).

## Haftungsausschluss und Marken

- Dieses Projekt ist eine unabhängige, inoffizielle Integration. Es steht in keiner Verbindung zu Zendure, wird nicht von Zendure unterstützt oder empfohlen.
- „Zendure“ und Produktnamen sind Marken ihrer Inhaber. Sie dienen nur der Beschreibung der Kompatibilität.
- Die Software wird „wie besehen“ ohne Gewährleistung bereitgestellt. Nutzung auf eigene Verantwortung. Die Apache License 2.0 schließt Gewährleistung und Haftung aus, soweit das Recht es zulässt. Haftung für Vorsatz, grobe Fahrlässigkeit und Personenschäden lässt sich nicht in jeder Rechtsordnung ausschließen.
