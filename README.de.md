# Zendure Cloud (nur lesend) für Home Assistant

> English primary version: [README.md](README.md)

Status: **Beta (0.1.0b1)**. Nur lesend. Keine Verbindung zu Zendure.

Domain: `zendure_cloud`.

## Funktion

Meldet sich mit Benutzername und Passwort an (wie die Zendure-App), findet die Geräte des Kontos und legt Home-Assistant-Entitäten an für:

- **Smart Meter D0:** Gesamtleistung, Leistung je Phase (1 bis 3), Gesamtenergie, Gesamteinspeisung, Verbrauch heute, Einspeisung heute.
- **SolarFlow 800 Pro:** Akku-Ladestand, Mindest- und Ziel-Ladestand, Akku-Temperatur, Ausgangsgrenze, maximale Wechselrichterleistung.
- Geräte, die für dein Konto freigegeben sind (Gast- oder Familienzugang), werden ebenfalls gefunden. Beide Konten zeigen dieselbe Anlage.
- **Nicht bestätigte Leistungsflüsse** (PV, Akku, Netz, Hausverbrauch, Off-Grid-Steckdose): werden angelegt, sind aber standardmäßig deaktiviert.

Welches Cloud-Feld zu welcher Entität wird und warum manche Felder nicht übernommen werden, steht in [docs/entity-catalog.de.md](docs/entity-catalog.de.md).

Jeder Sensor hat das Attribut `evidence_status`:

| Wert | Bedeutung |
|---|---|
| `verified` | Mit dem Wert verglichen, den die Zendure-App anzeigt. |
| `derived` | Folgt aus dem Aufbau der Antwort oder aus einer konsistenten Messung. Nicht mit der App verglichen. |
| `hypothesis` | Aus Feldnamen oder Beschriftungen plausibel. Nicht geprüft. Nicht für Automationen verwenden. |

## Installation

### HACS (benutzerdefiniertes Repository)

1. In HACS das Menü öffnen, **Benutzerdefinierte Repositories** wählen und dieses Repository als Kategorie **Integration** hinzufügen.
2. **Zendure Cloud (read-only)** installieren und Home Assistant neu starten.

### Manuell

1. Kopiere `custom_components/zendure_cloud/` in den Ordner `custom_components` deiner Home-Assistant-Konfiguration.
2. Home Assistant neu starten.

### Einrichtung

1. Einstellungen, Geräte und Dienste, **Integration hinzufügen**, nach „Zendure Cloud (nur lesend)“ suchen.
2. Konto, Passwort und den öffentlichen App-Schlüssel eintragen (siehe unten).

## Öffentlicher App-Schlüssel

Die Cloud verlangt einen signierten Anfrage-Header. Die Signatur nutzt einen öffentlichen Schlüssel, der Teil der Zendure-App ist. Der Schlüssel liegt nicht in diesem Repository, und das Projekt stellt ihn nicht bereit. Du brauchst den öffentlichen Schlüssel der Zendure-App. Im Formular als Base64-Text (SPKI-Format) eintragen. Home Assistant speichert ihn zusammen mit Konto und Passwort.

## Wichtiges Verhalten

- **Eine Sitzung pro Konto.** Zendure erlaubt nur eine aktive App-Sitzung. Die Anmeldung hier meldet die Zendure-App auf deinem Smartphone ab. Dort danach erneut anmelden.
- **Abfrage.** Alle 60 Sekunden, mit einer Sitzung. Eine neue Anmeldung erfolgt nur, wenn die Cloud die Sitzung ablehnt.
- **Neuanmeldung.** Ändert sich das Passwort, fragt Home Assistant erneut danach.
- **Keine Schreibzugriffe.** Die Integration sendet nur Leseanfragen. Sie kann keine Einstellungen ändern und keine Geräte steuern.

## Anmeldedaten oder App-Schlüssel ändern

Einstellungen, Geräte und Dienste, Zendure Cloud, die drei Punkte, **Neu konfigurieren**. Die neuen Werte werden vor dem Speichern geprüft.

## Fehlersuche

| Was du siehst | Was zu tun ist |
|---|---|
| „Dieselben Geräte sind bereits über einen anderen Eintrag eingerichtet“ | Verwende diesen Eintrag oder entferne ihn zuerst. |
| Eine Reparatur erscheint: „Neuanmeldung nötig“ | Öffne die Reparatur und melde dich erneut an. Die Reparatur verschwindet nach erfolgreicher Anmeldung. |
| „Die Zendure-Cloud hat nicht rechtzeitig geantwortet“ | Prüfe, ob dein Home-Assistant-System Internetzugang hat und `app.zendure.tech` auflösen kann. Dann erneut versuchen. |
| „Die Anmeldung wurde abgelehnt“ | Prüfe Konto und Passwort, dieselben, die du in der Zendure-App verwendest. |
| „Der öffentliche App-Schlüssel konnte nicht gelesen werden“ | Kopiere den gesamten Schlüssel erneut. Es ist ein langer Base64-Text. |
| „Für dieses Konto wurden keine SolarFlow- oder Smart-Meter-Geräte gefunden“ | Prüfe, ob die Geräte in der Zendure-App dem Konto zugeordnet sind. |
| Entitäten zeigen „nicht verfügbar“ | Lade die Diagnose herunter (Menü des Eintrags, Diagnose herunterladen). Sie zeigt die letzten Werte und den Status jedes Werts, ohne Zugangsdaten. |

## Tests

```
pip install -r requirements-test.txt
python -m pytest
```

Die Bibliothekstests laufen ohne Home Assistant. Die Integrationstests nutzen das Testwerkzeug von Home Assistant, das Linux braucht (es nutzt `fcntl`).

## Grenzen und Risiken

- Die Endpunkte sind von Zendure nicht dokumentiert. Sie können sich ohne Ankündigung ändern, dann funktioniert die Integration nicht mehr.
- Die Anfragesignatur stammt aus der App. Eine Änderung auf Serverseite bricht die Integration.
- Die Nutzungsbedingungen der Zendure-Website untersagen automatisierte Zugriffe. Ob sie für die App-API gelten, ist nicht geklärt. Nutzung auf eigene Verantwortung.
- Die Werte sind nicht geeicht. Nicht zur Abrechnung verwenden.
- Das Passwort liegt im Klartext in der Konfigurationsablage von Home Assistant.

## Lizenz

Apache License 2.0. Siehe [LICENSE](LICENSE).

## Haftungsausschluss und Marken

- Dieses Projekt ist eine unabhängige, inoffizielle Integration. Es steht in keiner Verbindung zu Zendure, wird nicht von Zendure unterstützt oder empfohlen.
- „Zendure“ und Produktnamen sind Marken ihrer Inhaber. Sie dienen nur der Beschreibung der Kompatibilität.
- Die Software wird „wie besehen“ ohne Gewährleistung bereitgestellt. Nutzung auf eigene Verantwortung. Die Apache License 2.0 schließt Gewährleistung und Haftung aus, soweit das Recht es zulässt. Haftung für Vorsatz, grobe Fahrlässigkeit und Personenschäden lässt sich nicht in jeder Rechtsordnung ausschließen.
