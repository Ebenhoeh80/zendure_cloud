# Plan zur Ersatzparität für Authorization Cloud Key / App-Token

> **Historische Evidenz:** Diese Seite dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen.

> Englische Primärfassung: [APP_TOKEN_PARITY_PLAN.md](APP_TOKEN_PARITY_PLAN.md) · Deutsche Fassung: [APP_TOKEN_PARITY_PLAN.de.md](APP_TOKEN_PARITY_PLAN.de.md)
>
> Status: **Untersuchung abgeschlossen; Discovery/MQTT live verifiziert, HTTP-Ersatzparität empirisch verworfen**
> Datum: 2026-12-15
> Evidenz: öffentliche Quelltextanalyse, Repositoryanalyse und autorisierte Live-Tests; keine Secret-Werte werden in diesem Repository gespeichert.

## 1. Ziel

Prüfen, ob der Zendure **Authorization Cloud Key** die Anmeldung mit Konto und Passwort für sämtliche bereits implementierten Cloud-Funktionen ersetzen kann:

- Polling und Gerätedetails;
- MQTT-Livewerte;
- eigene Geräte und Shared-/Guest-Geräte;
- Reauth und Reconfigure;
- Ablauf und Refresh-Verhalten;
- Energy-Store;
- Diagnostics und Secret-Redaktion;
- vollständige Kompatibilität des Passwortanmeldungspfads.

Kein OAuth-Migrationspfad. Öffentlicher RSA-App-Schlüssel, App-/Authorization-Token, Login-`accessToken`, Broker-Credentials und Gerätetokens bleiben getrennt.

## 2. Ergebnis

**Der App-Token ist nicht als Ersatz für die Passwortanmeldung verifiziert.** Live-Verifikation bestätigt Discovery/MQTT-Erfolg und verwirft HTTP-Bearer-/Detail-Parität.

Öffentliche, statisch belegte Aussagen sind konsistent:

1. Der App-Token ist Base64 und enthält typischerweise `<regionale-API-URL>.<appKey>`.
2. `/api/ha/deviceList` ist ein signierter Request mit `timestamp`, `nonce`, `clientid=zenHa` und SHA-1.
3. Die Antwort enthält `deviceList` und `mqtt`.
4. Es entsteht kein Login-`accessToken` und keine Antwort mit `serverNodeUrl`, `iotUrl`, `iotUserName` und verschlüsseltem `iotPassword`.
5. Unabhängige Integrationen nutzen diesen Pfad vor allem für Geräteerkennung, MQTT-Livewerte und optionales lokales zenSDK.
6. Keine öffentliche Quelle belegt Ablauf, Refresh, Widerruf oder einen Refresh-Endpunkt dieses App-Tokens.

Daher:

- Keine direkte Umwandlung des App-Tokens in einen `auth/app/token`-Login implementieren.
- Den App-Token nicht als `Blade-Auth` verwenden.
- Keine vollständige HTTP-Polling-Parität behaupten.
- Das Passwort-Login bleibt bis zu einem live verifizierten Vertragsnachweis der produktive Pfad.

## 3. Evidenzmatrix

| Bereich | Statische Evidenz | Live-Evidenz | Ergebnis |
|---|---|---|---|
| App-Token-Format | Öffentliche Implementierungen verwenden Base64 `<URL>.<appKey>` | Kein echtes Token | Format plausibel, Autorisierungssemantik offen |
| Geräteerkennung | Öffentliche `deviceList`-Implementierungen | Kein echter Account | Als Alternativpfad belegt |
| MQTT-Livewerte | Öffentliche MQTT-Credential-Auswertung | Kein echter Broker | Funktion belegt, TLS/Ablauf offen |
| HTTP-Details | Passwortlogin liefert bestehende Detailendpunkte | Kein Vergleichstest | Nicht aus App-Token belegt |
| Shared/Guest | Haupt-/Subaccount-Verhalten uneinheitlich öffentlich dokumentiert | Kein Guest-Test | Live-Verifikation erforderlich |
| Reauth | Öffentliche Integrationen konfigurieren die Verbindung neu | Kein Ablauftest | Nicht verifiziert |
| Refresh/Ablauf | Kein öffentlicher Vertrag gefunden | Kein Live-Test | Blockiert |
| Broker-Credentials | In öffentlichen HA-Antworten vorhanden | Kein echter Broker | Firmware-/regionabhängig offen |

## 4. Live-Verifikationstor

Eine Implementierung darf erst fortgesetzt werden, wenn ein autorisierter Maintainer alle Gate-A-Anforderungen mit redigierten Testdaten erfüllt.

### Gate A: Vertragsaufnahme

Nur synthetische beziehungsweise feldweise redigierte Werte erfassen:

1. App-Token-Format und Dekodierung.
2. Exakter `/api/ha/deviceList`-Request und Response-Umschlag.
3. `deviceList`-Felder für `DeviceRef`.
4. `mqtt`-Felder, Broker-Host/Port, TLS-Unterstützung und Topic-Namen.
5. Ob an anderer Stelle `accessToken`, `userId`, `serverNodeUrl`, `iotUrl`, `iotUserName` oder `iotPassword` geliefert werden.
6. Ob HTTP-Detailendpunkte das App-Token direkt akzeptieren oder eine separate Sitzung benötigen.
7. Ob eine Antwort einen Refresh-Token oder Ablaufzeitpunkt liefert.
8. HTTP-, JSON- und MQTT-Antworten für ungültige, abgelaufene und widerrufene Tokens.

### Gate B: Paritätsmatrix

Mit einem dedizierten Testaccount und einem Shared-/Guest-Account prüfen:

| Test | Passwortmethode | App-Token-Methode | Soll-Ergebnis |
|---|---|---|---|
| Eigene Geräte | vorhanden | neu | gleiche unterstützte Geräte-IDs |
| Shared-Geräte | vorhanden | neu | gleiche IDs oder dokumentierter Fallback |
| Zähler-HTTP-Detail | vorhanden | testen | gleiche Felder oder MQTT/localer Fallback |
| SolarFlow-HTTP-Detail | vorhanden | testen | gleiche Felder oder MQTT/localer Fallback |
| MQTT-Livewerte | vorhanden | neu | gleiche Route, Payload und Reconnect-Semantik |
| MQTT TLS/TCP | vorhanden | neu | nur serverseitig unterstütztes Transportprotokoll |
| Reauth | Passwort akzeptiert/abgelehnt | Token akzeptiert/abgelehnt | korrekter Repair/Reconfigure-Pfad |
| Reconfigure | Account/Passwort | Token-Ersetzung/Methodenwechsel | gleicher Eintrag und Account-ID |
| Geräteentfernung | vorhanden | neu | konsistente Entfernung veralteter Geräte |
| Energy-Store | vorhanden | neu | Totals nach Reload/Loginwechsel erhalten |
| Diagnostics | vorhanden | neu | keine Credentials oder Identifikatoren |
| Ablauf | vorhandener 401/Repair | Ablauf/Widerruf | definierte und getestete Semantik |

Kein Live-Capture darf Accountnamen, Seriennummern, vollständige Tokens, Passwörter oder Broker-Secrets in Logs oder Repositorydateien enthalten.

## 5. Exakter Implementierungsplan

### Phase 0: Vertragsfestlegung

- Gate-A-Nachweise in `docs/API.md` und `docs/FINDINGS.md` aufnehmen.
- Status des öffentlichen und des App-Token-Pfads aktualisieren.
- Entscheiden, ob der zweite Pfad sitzungsbasiertes HTTP, MQTT-only oder Hybrid ist.
- Keine erfundenen Grant-Typen oder Bearer-Header ergänzen.

### Phase 1: Client-Abstraktion

Separate Loginoperationen ergänzen und den Passwort-Pfad erhalten:

- `login(account, password)` bleibt unverändert.
- `login_app_token(app_token)` erst nach Live-Vertrag ergänzen.
- Expliziten Authentifizierungstyp statt Feldinferenz verwenden.
- Typisiertes Sessionergebnis mit optionalen Feldern zurückgeben.
- Separates Parsing für App-Token-Base64 und `/api/ha/deviceList`-Signatur ergänzen.

Datentypen und Felder:

- Loginmethode: `password` oder `app_token`;
- App-Token: Secret, gespeichert und redigiert;
- Sessiontoken: optional;
- stabile Account-/User-ID: optional, für Duplicate-/Accountprüfungen erforderlich;
- regionale Basis-URL: optional;
- Broker-Credentials: optional;
- Ablauf: optional und nur serverseitig belegt.

### Phase 2: Config Flow

- Setup fragt die Loginmethode ab.
- Passwortmodus fragt nur Account/Passwort.
- App-Token-Modus fragt nur das Token, sofern Gate A nichts anderes belegt.
- Reauth fragt methodeabhängig Passwort oder Token.
- Reconfigure erlaubt Tokenersatz und Methodenwechsel.
- Bestehende Entry-v2-Migration und Legacy-App-Key-Kompatibilität erhalten.
- Accountwechsel nur bei bekannter, übereinstimmender stabiler Account-ID zulassen.

### Phase 3: Erkennung, Polling und MQTT

- Own-/Shared-Merge und Duplicate-Schutz erst nach Bekanntheit der Sessionquelle wiederverwenden.
- Shared-Retry 600 s und Cache 3600 s nur erhalten, wenn der App-Token-Pfad denselben Shared-API-Vertrag bietet.
- MQTT nur bei vollständigen serverseitig belegten Credentials starten.
- Wenn nur `deviceList` und MQTT unterstützt werden, echte MQTT/zenSDK-Fallbacklogik statt HTTP-Parität behaupten.
- Wenn HTTP-Details das App-Token akzeptieren, bestehende Detailpfade und 401-Semantik wiederverwenden.

### Phase 4: Lebenszyklus

- Ungültiges App-Token löst einen methodenspezifischen Reauth-Repair aus.
- Live-Feed stoppen, bevor eine abgelehnte oder widerrufene Sitzung weiterverwendet wird.
- Login-Generation ändert die MQTT-Subscriptionen.
- Zweiter 401 darf bei App-Token-Einträgen keinen Passwort-Repair auslösen.
- Kein Refresh ohne serverseitigen Ablauf-/Refreshvertrag.
- Energy-Totals bei Loginwechsel oder Reload nicht zurücksetzen.

### Phase 5: Diagnostics und Sicherheit

Redigieren:

- Account;
- Passwort;
- App-Token;
- Session-/Access-Token;
- MQTT-Benutzername/Passwort;
- User-ID und stabile Account-ID;
- Titel und Geräteidentifikatoren.

Diagnostics dürfen nur Booleans oder Kategorien enthalten:

- Loginmethode;
- Token vorhanden/nicht vorhanden;
- MQTT verfügbar/nicht verfügbar;
- Sitzung abgelehnt/nicht abgelehnt;
- Geräteanzahl beziehungsweise Kategorien.

### Phase 6: Tests

Library-Tests:

- App-Token-Dekodierung und Fehlerformate.
- signierter `/api/ha/deviceList`-Request als Fixture.
- Response-Umschlag und Geräteparsing.
- optionales Credential-Handling.
- ungültige, abgelaufene, stale und widerrufene Antworten.
- keine Secrets in Exceptions oder Repr.

Home-Assistant-Tests:

- Setup, Reconfigure und Reauth für beide Methoden;
- falsche Account-/stabile-ID-Semantik;
- Shared-Geräte und Cache;
- MQTT Start/Stop/Reconnect;
- Energy-Store;
- Diagnostics-Redaktion;
- Übersetzungsschlüssel in allen Projektsprachen.

Qualitätsgates:

- Ruff und Format grün;
- Library-Suite grün;
- Home-Assistant-Suite in Linux/WSL grün;
- keine Live-Secrets, Seriennummern oder Accountwerte in Fixtures;
- vorhandene Passwortmethode bleibt grün.

## 6. Betroffene Dateien

- `const.py`
- `client/api.py`
- `client/mqtt_live.py`
- `config_flow.py`
- `coordinator.py`
- `diagnostics.py`
- `repairs.py`
- `strings.json`
- `translations/en.json`, `translations/de.json`, `translations/fr.json`, `translations/es.json`
- `tests/test_api.py`
- `tests/test_mqtt_live.py`
- `tests_ha/test_integration.py`
- `tests_ha/test_repairs.py`
- `tests_ha/test_mqtt_integration.py`
- `tests_ha/test_outages.py`
- `tests_ha/test_energy_sensors.py`
- `tests_ha/test_translations.py`
- `docs/API.md` und Sprachfassungen
- `docs/ENGINEERING.md` und Sprachfassungen
- `README.md` und Sprachfassungen
- `CHANGELOG.md` und Sprachfassungen

## 7. Release-Abnahmekriterien

Nur als vollständiger Ersatz veröffentlichen, wenn alle Bedingungen erfüllt sind:

1. App-Token-Setup mit dediziertem Live-Testaccount verifiziert.
2. App-Token-Session liefert alle aktuell gepollten HTTP-Details.
3. MQTT-Credentials und Reconnect live verifiziert.
4. Eigene und Shared-/Guest-Geräte mit mindestens einem echten Shared-Fall geprüft.
5. Reauth/Reconfigure enthält Ablauf- und Widerrufssemantik.
6. Kein Passwort für App-Token-Einträge erforderlich oder gespeichert.
7. Passwort-Einträge bleiben vollständig kompatibel.
8. Energy-Store, Diagnostics und Duplicate-Schutz bestehen.
9. Keine privaten Pfade, Tokens, Seriennummern oder Accounts in Quellen oder öffentlicher Historie.

Wenn diese Bedingungen nicht erfüllt sind, nur als klar benannter App-Token-Erkennungs-/MQTT-Modus veröffentlichen und HTTP-/lokale Grenzen explizit dokumentieren.

## 8. Optimierter autonomer LLM-Prompt

```text
ROLE
Du bist ein Senior-Integrationstechniker und unabhängiger Zendure-API-Investigator.

MISSION
Verifiziere, ob der Zendure Authorization Cloud Key/App-Token die bestehende Konto-/Passwort-Sitzung ohne Verlust einer implementierten Funktion ersetzen kann. Arbeite autonom, aber implementiere oder erschließe keinen Serververtrag, der nicht durch Quelltext oder eine redigierte Live-Antwort belegt ist.

CONSTRAINTS
- Trenne öffentlichen RSA-App-Key, Authorization Cloud Key/App-Token, Login-accessToken, Broker-Credentials und Gerätetokens.
- Keine echten Secrets, Accountdaten oder Seriennummern verwenden.
- Keine Issues, Kommentare, PRs, Reviews oder Releases veröffentlichen.
- Passwortlogin und bestehendes Verhalten vollständig erhalten.
- Jede Aussage als statisch verifiziert, lokal getestet, live verifiziert oder unverifiziert kennzeichnen.
- Vor der Implementierung stoppen, wenn Serververtrag, Ablauf oder Refresh nicht belegt sind.

EXECUTION PLAN
1. Lokale Anweisungen, Architektur, Tests und Projektkontext lesen.
2. Jede bestehende Funktion und jede Login-/Config-Abhängigkeit erfassen.
3. Öffentliche Doku, Quellcode und Live-Evidenz trennen.
4. App-Token-Base64 und signiertes `/api/ha/deviceList` verifizieren.
5. Prüfen, ob accessToken, userId, HTTP-Details oder MQTT-Credentials geliefert werden.
6. Redigierte Live-Testmatrix für Owner und Shared/Guest erstellen.
7. Setup, Polling, MQTT, Reauth, Reconfigure, Ablauf, Widerruf, Shared-Geräte, Energy-Store und Diagnostics testen.
8. Dateiliste und Änderungspunkte erst nach vollständiger Evidenz festlegen.
9. Nur belegte Modi implementieren; keine spekulativen Fallbacks.
10. Lint, Library-Suite und Linux/WSL-Home-Assistant-Suite ausführen.
11. Englische Hauptdoku sowie deutsche, französische und spanische Fassungen aktualisieren.

DELIVERABLES
- evidenzbasierter Schluss;
- Gate-A/B-Live-Testmatrix;
- exakter Implementierungsplan;
- Liste geänderter Dateien;
- Test- und Abnahmekriterien;
- redigierte Testnachweise;
- ausdrückliche Blocker und offene Punkte.

STOP CONDITIONS
- keine autorisierten Live-Testdaten;
- Serververhalten widerspricht der öffentlichen Quelle;
- App-Token liefert keine erforderlichen HTTP-/MQTT-/ID-Felder;
- Ablauf oder Refresh bleibt unbekannt;
- Passwortkompatibilität würde brechen.

SUCCESS CRITERION
Nur bei Live-, Redacted-Verifikation aller Matrixpunkte vollständige Ersatzparität behaupten. Andernfalls als Discovery-/MQTT-Modus oder partielle Parität kennzeichnen und die Grenze exakt dokumentieren.
```
