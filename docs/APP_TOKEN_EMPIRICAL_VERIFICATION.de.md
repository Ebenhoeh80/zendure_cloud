# Empirische Prüfung der Ersatzparität für den Authorization Cloud Key

> **Historische Evidenz:** Diese Seite dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen.

> Englische Primärfassung: [APP_TOKEN_EMPIRICAL_VERIFICATION.md](APP_TOKEN_EMPIRICAL_VERIFICATION.md) · Deutsche Fassung: [APP_TOKEN_EMPIRICAL_VERIFICATION.de.md](APP_TOKEN_EMPIRICAL_VERIFICATION.de.md)
>
> Vergleich: [LOGIN_METHOD_COMPARISON.md](LOGIN_METHOD_COMPARISON.md) · [LOGIN_METHOD_COMPARISON.de.md](LOGIN_METHOD_COMPARISON.de.md)
>
> Entitätsvergleich: [ENTITY_LOGIN_COMPARISON.md](ENTITY_LOGIN_COMPARISON.md) · [ENTITY_LOGIN_COMPARISON.de.md](ENTITY_LOGIN_COMPARISON.de.md)

Status: **Live-verifiziert teilweise; vollständige Ersatzparität verworfen**
Datum: 2026-12-15
Credentialquelle: autorisierter Bitwarden-Testeintrag
Evidenzniveau: live verifiziert gegen die Zendure-Cloud; keine Secret-Werte werden in Repositorydateien übernommen.

## Abschlussurteil

Die Aussage:

> **Eine vollständige Ersatzparität ist nicht belegt**

ist jetzt empirisch unterstützt und nicht nur eine negative Schlussfolgerung aus fehlendem Quellcode.

Live belegt:

- Der Authorization Cloud Key/App-Token ruft `/api/ha/deviceList` erfolgreich auf.
- Die Route liefert Geräte und MQTT-Credentials.
- Cloud-MQTT akzeptiert sowohl die App-Token-Route als auch den Passwortpfad.
- Das Passwortlogin liefert `accessToken`, `serverNodeUrl`, `iotUrl`, `iotUserName` und `iotPassword`.
- Der App-Token wird von den bestehenden HTTP-Own-, Shared- und Detail-Endpunkten abgelehnt.
- HTTP-Detail-Endpunkte liefern mit dem Passwort-`accessToken` echte Daten.
- Ein synthetisch ungültiger App-Key ergibt einen erfolgreichen HTTP-Umschlag mit leerer Geräteliste und leerem MQTT-Objekt.

Damit sind Geräteerkennung und MQTT teilweise belegt. Eine HTTP-Sitzungsersetzung ist widerlegt.

## Live-Evidenzmatrix

| Fähigkeit | Live-Ergebnis | Evidenzklasse |
|---|---|---|
| App-Token-Format | HTTPS-URL plus App-Key decodiert; Live-Route akzeptiert | Live-verifiziert |
| `/api/ha/deviceList` | HTTP 200, `code=200`, `success=true`, ein Gerät, MQTT vorhanden | Live-verifiziert |
| Wiederholte Discovery nach Passwortlogin | HTTP 200, `code=200`, `success=true`, ein Gerät | Live-verifiziert |
| App-Token-MQTT-Broker | Verbindung akzeptiert, Return Code 0, kein TLS in diesem Test | Live-verifiziert |
| Passwortlogin | HTTP 200, `code=200`, `success=true`; Session- und IoT-Felder vorhanden | Live-verifiziert |
| Passwort-MQTT-Broker | Broker-Passwort entschlüsselt; Return Code 0 | Live-verifiziert |
| Passwort-Eigene-Geräte | Zwei eigene Geräte | Live-verifiziert |
| Passwort-Shared-Geräte | Ein System und zwei Shared-Geräte | Live-verifiziert |
| App-Token-Eigene-Geräte | Ein Gerät über `/api/ha/deviceList` | Live-verifiziert |
| App-Token-Identitätsüberlappung | Ein App-Token-Gerät überlappte das Passwort-Eigen- und Shared-Set | Live-verifiziert |
| App-Token als Bearer bei eigener Liste | HTTP 200, Payload `code=401`, `success=false` | Live-verifiziert |
| App-Token als Bearer bei Shared-Liste | HTTP 200, Payload `code=401`, `success=false` | Live-verifiziert |
| App-Token als Bearer bei Detail | Payload `code=401` für beide getesteten numerischen IDs | Live-verifiziert |
| Passwort-Session-Detail | HTTP 200, Payload `code=200`, `data` vorhanden | Live-verifiziert |
| Ungültiger App-Key | HTTP 200, `code=200`, `success=true`, null Geräte, kein MQTT | Live-verifiziert |
| Ablauf, Widerruf und Refresh | Kein Ablauf-/Refreshfeld oder Zeitgrenzen-Live-Test | Unverifiziert |
| Separater Guest-Account | Nur der autorisierte Haupttestaccount wurde geprüft | Unverifiziert |
| Reauth und Reconfigure | Passwortpfade existieren im Quelltext; App-Token-Pfade fehlen | Statisch plus Live-Evidenz |
| Energy Store und Diagnostics | Loginunabhängig beziehungsweise noch nicht für App-Token geprüft | Statisch |

## Warum die negative Aussage empirisch belastbar ist

Vollständige Ersatzparität erfordert mindestens:

1. Der App-Token initialisiert eine nutzbare HTTP-Sitzung.
2. Bestehende Own-, `/hems/...`- und Detail-Endpunkte akzeptieren ihn.
3. MQTT-Credentials oder ein gleichwertiger Liveweg existieren.
4. Eigene/Shared/Guest-Geräte entsprechen dem Passwortaccount.
5. Reauth/Reconfigure/Revoke/Ablauf funktionieren.
6. Passworteinträge bleiben kompatibel.

Der Live-Test widerlegt Punkt 2:

- Full App-Token als Bearer: Own-/Shared-Listen und Details liefern `code=401`.
- App-Key als Bearer: dieselben Own-/Shared-Ergebnisse `code=401`.
- Passwort-`accessToken`: Details liefern `code=200` und `data`.

Der ungültige App-Key erzeugt keinen Auth-Fehler. Er ergibt eine leere erfolgreiche Discovery-Antwort. Diese Semantik darf nicht still als Reauth-Behandlung interpretiert werden.

## Teilweise verifizierte Fähigkeiten

### Geräteerkennung

`/api/ha/deviceList` lieferte ein Gerät für den autorisierten Account. Das Passwortlogin lieferte zwei eigene und zwei Shared-Geräte. Die Mengen reichen nicht für vollständige Geräteparität, aber eine Identitätsüberlappung bestand.

### MQTT

Die App-Token-Discovery lieferte `clientId`, `url`, `username` und `password`. Die Brokerverbindung wurde mit Return Code 0 akzeptiert.

Das Passwortlogin lieferte `iotUrl`, `iotUserName`, `iotPassword` und `accessToken`. Broker-Passwortentschlüsselung und Brokerverbindung waren erfolgreich.

Beide Wege lieferten in diesem Test MQTT-Livezugang. Der Transport war Plain-TCP/Port 1883; kein TLS-Ergebnis wurde festgestellt.

### Shared/Guest

Das Passwortlogin erkannte ein Shared-System und zwei Shared-Geräte. Die App-Token-Discovery lieferte ein Gerät und hatte eine Identitätsüberlappung mit dem Own-/Shared-Satz. Ein separater Guest-Account wurde nicht getestet.

## Verbleibende Blocker

Auch nach dem Live-Test bleiben offen:

- feste App-Token-Lebensdauer;
- serverseitiger Ablaufzeitpunkt oder Refreshmechanismus;
- automatische App-Token-Widerrufssemantik;
- Reauth für abgelaufene oder widerrufene App-Tokens;
- Akzeptanz des App-Tokens durch bestehende HTTP-Detailendpunkte;
- vollständige Guest-/Secondary-Account-Parität;
- Geräteerkennung über weitere Accounts;
- MQTT-TLS-Unterstützung;
- Verhalten nach längerer Inaktivität oder Tokenrotation.

## Implementierungsentscheidung

Implementiere den App-Token noch nicht als Ersatz für `ZendureApi.login(account, password)`.

Die verifizierte Grenze ist:

- Passwortlogin als Default- und Kompatibilitätsweg behalten;
- `/api/ha/deviceList` nur als separate Discovery-/MQTT-Funktion behandeln;
- App-Token nicht als `Blade-Auth` an bestehende HTTP-Details senden;
- keine Shared-/Guest-Parität behaupten;
- kein Ablauf- oder Refreshverhalten erfinden;
- App-Token-Reauth/Reconfigure und Diagnostics erst nach Live-Vertragstests ergänzen.

## Optimierter autonomer LLM-Prompt

```text
ROLE
Du bist ein Senior-Zendure-Integrationstechniker. Du arbeitest autonom, erzeugst evidenzbasierte Aussagen und erschließt keinen API-Vertrag aus Annahmen.

MISSION
Empirisch verifizieren, ob der Zendure Authorization Cloud Key/App-Token Konto-/Passwortlogin für sämtliche implementierten Fähigkeiten ersetzen kann: Polling, HTTP-Details, MQTT, Own-/Shared-/Guest-Erkennung, Reauth/Reconfigure, Ablauf/Widerruf/Refresh, Energy Store und Diagnostics.

AUTORISIERUNG
Nur ausdrücklich autorisierte Credentials oder Testaccounts verwenden. Bitwarden oder einen freigegebenen Secret Manager nur für das Mindest-Credential einsetzen. Keine Secret-Werte, vollständigen Accountnamen, Seriennummern oder privaten Pfade ausgeben, loggen, committen oder in Dateien übernehmen.

EVIDENCE RULE
Jede Aussage genau als eine Klasse kennzeichnen:
- source-verified
- statically verified
- locally tested
- live-verified
- unverified

STOP CONDITION
Implementierung stoppen, sobald ein Live-Test HTTP-Sitzungsparität oder Serverablauf/Refresh/Guest-Semantik widerlegt. Discovery-/MQTT-Erfolg ist keine HTTP-Parität.

EXECUTION PLAN
1. Lokale Projektanweisungen, Branch, Arbeitsbaum und Projektkontext lesen.
2. Passwortlogin, HTTP-Endpunkte, MQTT, Shared/Guest, Reauth/Reconfigure, Energy Store und Diagnostics erfassen.
3. Nur autorisierten Zendure-App-Token und Account-Test-Credential abrufen.
4. Base64/Region in-Memory verifizieren und keinen Secret-Readback ausgeben.
5. `/api/ha/deviceList` mit dem signierten HA-Protokoll aufrufen.
6. Passwortlogin aufrufen und nur Feldnamen und Präsenz-Booleans erfassen.
7. Own-/Shared-Geräteidentitäten als in-Memory-Sets vergleichen.
8. App-Token, App-Key und Passwort-accessToken als Bearer an Own-/Shared-/Detail-Endpunkten testen.
9. App-Token- und Passwort-MQTT-Broker ohne Publish oder Wildcard-Datensammlung verbinden.
10. Synthetisch ungültigen App-Key testen und HTTP-Fehler, Payload-Code und Empty-Discovery trennen.
11. Discovery nach Passwortlogin wiederholen und Sessioninteraktion prüfen.
12. Ablauf/Widerruf/Refresh nur bei serverseitig sichtbarem Vertrag testen.
13. Library-Suite und Linux/WSL-Home-Assistant-Suite ausführen.
14. Englische und deutsche Evidenzdokumente aktualisieren.

OUTPUT REQUIREMENTS
- exakte Live-Request- und Ergebnisklassen;
- secretfreie Evidenzmatrix;
- exakte Matching-/Mismatch-Counts;
- HTTP-401-/Empty-List-/Empty-MQTT-Differenzen;
- MQTT-Transport- und Return-Code-Evidenz;
- ausdrückliche Blocker und offene Punkte;
- Implementierungsgrenze und nächste Gates.

ACCEPTANCE RULE
Vollständige Ersatzparität nur behaupten, wenn Live-Tests jede Fähigkeit beweisen:
- HTTP-Own-/Shared-/Guest-Erkennung;
- HTTP-Detailendpunkte;
- MQTT-Liveweg;
- Reauth/Reconfigure;
- Ablauf/Widerruf/Refresh;
- Energy Store;
- Diagnostics;
- Passwortkompatibilität.

Bei jedem Fehlschlag genaue Teilfähigkeit nennen und nicht zur vollständigen Ersatzparität hochstufen.
```
