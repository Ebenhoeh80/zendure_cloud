# Sicherheitsrichtlinie

> English primary version: [SECURITY.md](SECURITY.md) · Deutsche Fassung: [SECURITY.de.md](SECURITY.de.md) · Version française: [SECURITY.fr.md](SECURITY.fr.md) · Versión en español: [SECURITY.es.md](SECURITY.es.md)

Diese Richtlinie gilt für dieses Repository.

## Unterstützte Versionen

Nur die **neueste Veröffentlichung** erhält Sicherheitskorrekturen. Aktualisiere bitte zuerst und
prüfe, ob das Problem noch besteht.

## Eine Schwachstelle melden

1. **Eröffne kein öffentliches Issue.**
2. Öffne im Repository den Tab **Security** und wähle **Report a vulnerability** (private Meldung
   über GitHub).
3. Beschreibe, was du gefunden hast, wie man es reproduziert, welche Version betroffen ist und
   welche Auswirkung es hat.

Ich arbeite an diesem Projekt in meiner Freizeit und antworte nach bestem Bemühen, meist innerhalb
weniger Tage. Ich stimme mich gern mit dir über eine abgestimmte Veröffentlichung ab und nenne
dich auf Wunsch als Entdecker.

## Was im Umfang liegt

- Der Integrationscode in `custom_components/zendure_cloud` und das Release-ZIP.
- Wie die Integration Passwort, Tokens und den App-Public-Key speichert, protokolliert und
  überträgt.

Nicht im Umfang: Schwachstellen im Cloud-Dienst des Herstellers, in der Firmware der Geräte oder
in Home Assistant selbst. Melde sie bitte dem jeweiligen Hersteller oder Projekt.

## Hinweise zu dieser Integration

- Das Konto-Passwort liegt in der Konfigurationsspeicherung von Home Assistant. Der öffentliche RSA-App-Schlüssel ist im Integrationscode und Release-ZIP enthalten; er ist ein öffentlicher Protokollschlüssel, kein Kontozugang. Schütze den Zugriff auf deine Home-Assistant-Konfiguration und Backups, da sie das Passwort enthalten.
- Passwörter, Tokens, Kontodaten und Geräte-Kennungen dürfen nie in Logs oder Diagnosen erscheinen.
  Der Diagnose-Download schwärzt sie. Wenn du eine findest, die nicht geschwärzt ist, ist das eine
  Schwachstelle: bitte privat melden.
- Die MQTT-Live-Verbindung verwendet verifiziertes TLS auf Port 8883. Der Broker-Host ist auf die dokumentierte Zendure-MQTT-Host-Positivliste beschränkt, Paho prüft eine Zertifikatskette gegen die eingebettete Zendure-EMQ-RootCA. Klartext-TCP Port 1883 wird für Live-MQTT-Credentials nicht verwendet. Verifiziertes TLS schützt Broker-Credentials und Sitzungstoken während der Übertragung.
- Der eingebettete App-Public-Key ist absichtlich öffentlich. Veröffentliche keine Konto-Passwörter, Sitzungs- oder Broker-Tokens, Kontodaten oder Geräte-Kennungen in Issues oder Pull Requests.
