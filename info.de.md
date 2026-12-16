# Zendure Cloud (nur lesend)

> English primary version: [English](info.md) · Deutsche Fassung: **Deutsch** · Version française: [Français](info.fr.md) · Versión en español: [Español](info.es.md)

Home-Assistant-Integration nur zum Lesen für Zendure-Geräte im Zendure-Konto. Sie nutzt denselben
Cloud-Dienst wie die Zendure-App. Status: 1.0.1 stabiles rein lesendes Release; die Cloud-Schnittstelle ist nicht offiziell dokumentiert. Keine Zugehörigkeit zu Zendure.

## Funktionen

- **Smart Meter D0:** Gesamtleistung, Leistung je Phase, Gesamtenergie und Einspeisung, Energie heute.
- **SolarFlow 800 Pro2:** Akku-Ladestand und Grenzen, Akku-Temperatur, Ausgangsgrenze,
  maximale Wechselrichterleistung.
- **Eigene und freigegebene Geräte:** Geräte, die für dein Konto freigegeben sind (Gast- oder
  Familienzugang über das Home-System), werden ebenfalls gefunden. Ein Gastkonto funktioniert, wenn
  die Anlage ihm freigegeben ist.
- **Live-Werte:** Der MQTT-Broker der Zendure-Cloud liefert Live-Werte für Smart Meter und SolarFlow,
  zwischen den Abfragen (standardmäßig alle 60 Sekunden). Die Integration liest sie nur.
- Nicht bestätigte Werte (Hypothesen) werden angelegt, sind aber standardmäßig deaktiviert. Jeder
  Sensor hat das Attribut `evidence_status` (`verified`, `derived` oder `hypothesis`).

## Einrichtung

1. Einstellungen, Geräte und Dienste, **Integration hinzufügen**, nach "Zendure Cloud (read-only)" suchen.
2. Konto und Passwort eingeben. Der öffentliche App-Schlüssel von Zendure ist in diesem Projekt enthalten und kein Kontozugang.
3. Optional: Das Abfrage-Intervall unter Einstellungen > Geräte & Dienste > Zendure Cloud (read-only) > Konfigurieren ändern. Standard 60 Sekunden, Bereich 10 bis 300 Sekunden. Kürzere Intervalle senden mehr Anfragen an die Cloud.

## Grenzen

- Nur lesend: Die Integration kann keine Einstellungen ändern und keine Geräte steuern.
- Eine aktive Sitzung pro Konto: In unseren Tests meldete die Anmeldung hier die Zendure-App ab.
- Zendure dokumentiert diese Cloud-Schnittstelle nicht. Sie kann sich ohne Ankündigung ändern, dann
  funktioniert die Integration nicht mehr.
- Die Werte sind nicht kalibriert. Nicht für Abrechnungen verwenden.
- Sicherheit: Das Konto-Passwort und der App-Public-Key liegen im Klartext im Konfigurationseintrag
  von Home Assistant.
- Sicherheit: Klartext-TCP auf Port 1883 bleibt der Kompatibilitätsstandard. Verifiziertes TLS auf Port 8883 pinnt die Zendure-EMQ-RootCA und prüft Leaf/Issuer sowie RSA-Signaturen. Das private Zertifikat hat keinen öffentlichen DNS-SAN; deshalb wird der öffentliche Hostnamenabgleich nach dem separaten Host-/Ketten-Preflight deaktiviert.

Vollständige Dokumentation, Fehlersuche und Risiken: [README](https://github.com/Ebenhoeh80/zendure_cloud/blob/main/README.de.md).
