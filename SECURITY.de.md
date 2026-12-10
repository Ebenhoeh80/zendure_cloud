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

- Das Passwort und der App-Public-Key liegen in der Konfigurationsspeicherung von Home Assistant.
  Schütze den Zugriff auf deine Home-Assistant-Konfiguration und Backups entsprechend.
- Passwörter, Tokens, Kontodaten und Geräte-Kennungen dürfen nie in Logs oder Diagnosen erscheinen.
  Der Diagnose-Download schwärzt sie. Wenn du eine findest, die nicht geschwärzt ist, ist das eine
  Schwachstelle: bitte privat melden.
- Die MQTT-Live-Verbindung führt als unverschlüsseltes TCP (Port 1883) zum Broker der Cloud. Der Code
  verwendet kein TLS. Ob der Broker TLS anbietet, ist nicht geprüft. Broker-Passwort und
  Sitzungs-Token gehen daher unverschlüsselt über das Netz; das Token dient als MQTT-Client-ID. Wer
  den Datenverkehr zwischen deinem Home-Assistant-System und dem Broker mitlesen kann, kann beides
  lesen. Ob die Integration das beheben kann, hängt davon ab, ob der Broker TLS anbietet.
- Veröffentliche den App-Public-Key und Geräte-Kennungen nicht in Issues oder Pull Requests.
