# Zendure Cloud (read-only)

Read-only Home Assistant integration for Zendure devices on your Zendure account. It uses the same
cloud service as the Zendure app. Status: beta. Not affiliated with Zendure.

## What it does

- **Smart Meter D0:** total power, power per phase, total energy and export, energy today.
- **SolarFlow 800 Pro:** battery state of charge and limits, battery temperature, output limit,
  maximum inverter power.
- **Own and shared devices:** devices shared with your account (guest or family access through the
  home system) are found as well. A guest account works when the system is shared with it.
- **Live values:** the MQTT broker of the Zendure cloud delivers live values for the smart meter and
  the SolarFlow, between the polls every 60 seconds. The integration only reads them.
- Unverified power flows are created, but disabled by default. Each sensor has an
  `evidence_status` attribute (`verified`, `derived` or `hypothesis`).

## Setup

1. Settings, Devices and services, **Add integration**, search for "Zendure Cloud (read-only)".
2. Enter the account, the password and the Zendure app public key. The key is not included in
   this project; you need to obtain it yourself.

## Limits

- Read-only: the integration cannot change settings or control devices.
- One active session per account: signing in here logs out the Zendure app.
- Zendure does not document this cloud API. It can change without notice and then the integration
  stops working.
- Values are not calibrated. Do not use them for billing.

Full documentation, troubleshooting and risks: [README](https://github.com/Ebenhoeh80/zendure_cloud/blob/main/README.md).

<details>
<summary>Deutsch</summary>

## Zendure Cloud (nur lesend)

Home-Assistant-Integration nur zum Lesen für Zendure-Geräte im Zendure-Konto. Sie nutzt denselben
Cloud-Dienst wie die Zendure-App. Status: Beta. Keine Zugehörigkeit zu Zendure.

### Funktion

- **Smart Meter D0:** Gesamtleistung, Leistung je Phase, Gesamtenergie und Einspeisung, Energie heute.
- **SolarFlow 800 Pro:** Akku-Ladestand und Grenzen, Akku-Temperatur, Ausgangsgrenze, maximale
  Wechselrichterleistung.
- **Eigene und freigegebene Geräte:** Geräte, die für dein Konto freigegeben sind (Gast- oder
  Familienzugang über das Home-System), werden ebenfalls gefunden. Ein Gastkonto funktioniert, wenn
  die Anlage ihm freigegeben ist.
- **Live-Werte:** Der MQTT-Broker der Zendure-Cloud liefert Live-Werte für Smart Meter und SolarFlow,
  zwischen den Abfragen alle 60 Sekunden. Die Integration liest sie nur.
- Nicht bestätigte Leistungsflüsse werden angelegt, sind aber standardmäßig deaktiviert. Jeder
  Sensor hat das Attribut `evidence_status` (`verified`, `derived` oder `hypothesis`).

### Einrichtung

1. Einstellungen, Geräte und Dienste, **Integration hinzufügen**, nach „Zendure Cloud (read-only)“ suchen.
2. Konto, Passwort und den App-Public-Key der Zendure-App eingeben. Der Schlüssel ist nicht Teil
   dieses Projekts; du musst ihn selbst beschaffen.

### Grenzen

- Nur lesend: Die Integration kann keine Einstellungen ändern und keine Geräte steuern.
- Eine aktive Sitzung pro Konto: Die Anmeldung hier meldet die Zendure-App ab.
- Zendure dokumentiert diese Cloud-Schnittstelle nicht. Sie kann sich ohne Ankündigung ändern, dann
  funktioniert die Integration nicht mehr.
- Die Werte sind nicht kalibriert. Nicht für Abrechnungen verwenden.

Vollständige Dokumentation, Fehlersuche und Risiken: [README](https://github.com/Ebenhoeh80/zendure_cloud/blob/main/README.de.md).

</details>
