# Vergleich der Zendure-Anmeldemethoden: Benutzer/Passwort und App-Token

> **Historische Evidenz:** Diese Seite dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen.

> Englische Primärfassung: [LOGIN_METHOD_COMPARISON.md](LOGIN_METHOD_COMPARISON.md) · Deutsche Fassung: [LOGIN_METHOD_COMPARISON.de.md](LOGIN_METHOD_COMPARISON.de.md)
>
> Status: **Empirischer Live-Vergleich, 2026-12-15**
> Evidenz: autorisierte Zendure-Test-Credentials in Bitwarden; keine Secret-Werte werden hier aufgenommen.
> Terminologie: App-Token bedeutet den Zendure- **Authorization Cloud Key**, nicht den öffentlichen RSA-App-Key oder den Passwortlogin-`accessToken`.

## Zusammenfassung

| Methode | Geräteerkennung | HTTP-Polling/Details | MQTT-Livewerte | Reauth/Reconfigure | Evidenz |
|---|---|---|---|---|---|
| **Benutzer/Passwort** | Eigene und Shared-Geräte über bestehende HTTP-Pfade | **Live verifiziert** für getestete Zähler- und SolarFlow-IDs | **Live verifiziert** mit Login-Brokerdaten | Im Quelltext und in HA-Tests implementiert | Live-verifiziert, lokal getestet |
| **Authorization Cloud Key/App-Token** | **Live verifiziert** über `/api/ha/deviceList` | **Live abgelehnt** als Bearer/Sitzung: eigene/Shared-Listen und Detailaufrufe lieferten Payload `code=401` | **Live verifiziert**; Brokerdaten geliefert und Brokerverbindung erfolgreich | In dieser Integration nicht implementiert | Teilweise live-verifiziert |

**Kernergebnis:** Der App-Token kann einen Geräteerkennungs-/MQTT-Pfad unterstützen, ist aber kein HTTP-Sitzungsersatz für die bestehende Integration.

## Detailvergleich

| Bereich | Benutzer/Passwort | Authorization Cloud Key/App-Token | Ergebnis und Evidenz |
|---|---|---|---|
| **Benutzereingabe** | Account und Passwort | Authorization Cloud Key aus der Zendure-App | Passwort implementiert; App-Token-Unterstützung fehlt. Statische Quelle: `config_flow.py:95-179`. |
| **Credential-Bedeutung** | Account-Credential für eine Server-Sitzung | Base64-HA-/API-Authorization-Token mit regionaler API-URL und appKey | Beide Begriffe bleiben getrennt; keines ist der öffentliche RSA-Protokollkey. App-Token-Format live verifiziert. |
| **Authentifizierungsanfrage** | `POST auth/app/token` mit `grantType=password`, `appType=Android`, Account, Passwort und leerem Tenant | `POST <Region>/api/ha/deviceList` mit signierten HA-Headern und appKey-Body | Passwort live: HTTP 200, `code=200`, `success=true`. App-Token live: dieselbe Success-Antwort. Statisch: `client/api.py:185-211`. |
| **Sitzungs-ID** | Login liefert `accessToken` | `/api/ha/deviceList` liefert Geräte- und MQTT-Daten, aber keine Passwortlogin-Sessionantwort | Passwort live enthielt `accessToken`, `serverNodeUrl`, `userId`, `iotUrl`, `iotUserName`, `iotPassword`. Die App-Token-Route etablierte keine HTTP-Sitzung. Live-verifiziert. |
| **Bearer-Authentifizierung** | `Blade-Auth: bearer <accessToken>` | Volltoken und appKey wurden als Bearer-Werte getestet | Passwort-Own-/Shared-/Detailaufrufe erfolgreich. App-Token und appKey lieferten Payload `code=401`. Live-verifiziert. |
| **Eigene Geräte** | Own-Consumer-Liste: 2 Geräte live | `/api/ha/deviceList`: 1 Gerät live | Beide Pfade funktionieren, aber Counts belegen keine vollständige Geräteparität. Live-verifiziert. |
| **Shared/Guest-Geräte** | Shared-Home-System-Liste: 1 System und 2 Shared-Geräte live | Discovery-Überlappung vorhanden, aber kein vollständiger Shared-/Guest-Test | Passwort-Shared-Pfad implementiert und live verifiziert. App-Token-Guest-Vollständigkeit unverifiziert. Statisch: `client/api.py:255-283`. |
| **Zähler-HTTP-Detail** | `device/ct/circuit/detail` lieferte `code=200` und Daten | Testauf App-Token-Bearer lieferte `code=401` | HTTP-Parität live verworfen. |
| **SolarFlow-HTTP-Detail** | `device/solarFlow/detail` lieferte `code=200` und Daten | Testauf App-Token-Bearer lieferte `code=401` | HTTP-Parität live verworfen. |
| **Cloud-MQTT** | Broker-Host, User, verschlüsseltes Passwort und Client-ID aus Login-Daten | `/api/ha/deviceList` lieferte `clientId`, `url`, `username` und `password` | Beide Brokerverbindungen live mit MQTT Return Code 0 erfolgreich. Nur Plain TCP/Port 1883 getestet; kein TLS-Nachweis. |
| **Broker-Passwort** | Passwort mit öffentlichem RSA-Protokollmechanismus entschlüsselt | Broker-Passwort kam direkt im MQTT-Discovery-Objekt | Passwort-Entschlüsselung live verifiziert. App-Token-MQTT-Credentials nur für diesen Account und Route live verifiziert. |
| **Pollingintervall** | Coordinator pollt standardmäßig alle 60 Sekunden; konfigurierbar | Kein App-Token-Coordinatorpfad vorhanden | Passwort implementiert und lokal getestet. App-Token-Polling nicht implementiert. |
| **Ungültige Credentials** | `AuthError`/401; falsches Passwort führt zu Reauth-Repair | Synthetisch ungültiger appKey ergab HTTP 200, Payload `code=200`, `success=true`, null Geräte und kein MQTT | Unterschiedliche Serversemantik. Ungültiger App-Key darf nicht ohne Live-Vertrag in Passwort-Reauth-Semantik übernommen werden. |
| **Reauth** | Passwort-Reauth fragt das Passwort ab und lädt den Eintrag neu | Kein App-Token-Reauth-Schritt vorhanden | Passwortquelltext und Tests vorhanden. App-Token-Reauth nicht implementiert und unverifiziert. |
| **Reconfigure** | Account/Passwort änderbar; Legacy-Key-Kompatibilität erhalten | Kein App-Token-/Methodenwechsel vorhanden | Passwort-Reconfigure implementiert; App-Token-Reconfigure unverifiziert. |
| **Stabile Account-ID** | Passwortlogin liefert `userId` für die Eintrag-ID | Live-Discovery etablierte keinen Passwort-Session-`userId`-Vertrag | App-Token-Duplicate-/Accountprüfungen unverifiziert. |
| **Own-/Shared-Cache** | 600-s-Shared-Retry und 3600-s-Cache vorhanden | Kein entsprechender App-Token-Pfad implementiert | Statisch für Passwort; App-Token-Verhalten nicht implementiert. |
| **Ablauf** | Passwortsession-Ablauf wird über 401/Re-login/Reauth behandelt | Keine feste App-Token-Lebensdauer oder kein Ablauffeld live verifiziert | Über normale 401-Semantik hinaus unverifiziert; App-Token-Refresh unverifiziert. |
| **Widerruf** | Passwort-/Sessionwiderruf nur über 401-Semantik abgedeckt | Kein App-Token-Widerrufspfad oder Live-Test | Unverifiziert. |
| **Energy Store** | Bestehende Totals überleben Reload, da der Store Eintrag gebunden ist | Kein Loginmethodenwechsel im Quelltext; kein App-Token-Livetest | Statisch und außerhalb des Credential-Vergleichs. |
| **Diagnostics** | Account, Passwort und IDs werden redigiert | App-Token würde zusätzlich Token-, Account- und MQTT-Credentials erfordern | Passwort-Diagnostics vorhanden; App-Token-Redaktion nicht implementiert. |
| **Kompatibilität** | Vollständiges bestehendes Integrationsverhalten | App-Token kann diese Implementierung nicht ohne neue Discovery-/MQTT-/HTTP-Vertragsebene ersetzen | Passwort bleibt Standardpfad. |

## Live-Zahlen und Identitätsabgleich

Der Vergleich enthielt keine Secret-Ausgabe:

| Messwert | Live-Wert |
|---|---:|
| Passwortlogin | 200, `code=200`, `success=true` |
| Passwortlogin-Felder | `accessToken`, `serverNodeUrl`, `userId`, `iotUrl`, `iotUserName`, `iotPassword` vorhanden |
| Passwort-Eigene-Geräte | 2 |
| Passwort-Shared-Systeme | 1 |
| Passwort-Shared-Geräte | 2 |
| App-Token `/api/ha/deviceList`-Geräte | 1 |
| App-Token-Geräte, die das Passwort-Eigen-Set überlappen | 1 |
| App-Token-Geräte, die das Passwort-Shared-Set überlappen | 1 |
| App-Token Own-List-Bearer-Test | Payload `code=401` |
| App-Token Shared-List-Bearer-Test | Payload `code=401` |
| App-Token Zähler-/SolarFlow-Detail-Bearer-Test | Payload `code=401` |
| Passwort Zähler-/SolarFlow-Detail-Test | Payload `code=200` mit `data` |
| App-Token-MQTT-Broker-Return-Code | 0 |
| Passwort-MQTT-Broker-Return-Code | 0 |

## Entscheidungsmatrix

| Voraussetzung für vollständigen Ersatz | Benutzer/Passwort | App-Token | Vollständiger Ersatz? |
|---|---|---|---|
| Account-/Sessionlogin | Ja, live und Quelltext belegt | Keine HTTP-Sitzung etabliert | **Nein** |
| Eigene Geräte per HTTP | Ja | Discoveryroute vorhanden, aber nicht bestehender Bearer-HTTP-Pfad | **Teilweise** |
| Shared-Geräte per HTTP | Ja | Shared-Bearerpfad lieferte `401`; Guest nicht getestet | **Nein** |
| Zähler-HTTP-Detail | Ja | `401` | **Nein** |
| SolarFlow-HTTP-Detail | Ja | `401` | **Nein** |
| MQTT-Livewerte | Ja | Ja, Live-Brokerverbindung | **Teilweise ja** |
| Reauth | Ja | Keine App-Token-Implementierung | **Nein** |
| Reconfigure | Ja | Keine App-Token-Implementierung | **Nein** |
| Ablauf/Refresh/Widerruf | Nur normale 401-Sitzung; kein vollständiger Refreshvertrag getestet | Unverifiziert | **Nein** |
| Energy-Store-/Diagnostics-Kompatibilität | Vorhanden | Nicht als App-Token-Vertrag implementiert | **Nicht verifiziert** |

## Sichere Implementierungsgrenze

1. Konto/Passwort als Default- und rückwärtskompatiblen Pfad behalten.
2. Authorization Cloud Key oder appKey nicht als `Blade-Auth` an bestehende HTTP-Details senden.
3. App-Token-Discovery/MQTT nur als getrennten Modus behandeln, wenn später ein expliziter Vertrag implementiert wird.
4. Keine vollständige Shared-/Guest-Parität aus Discovery-Überlappung ableiten.
5. Keine App-Token-Ablauf-, Refresh- oder Widerrufslogik erfinden.
6. Bis zu einem serverseitig verifizierten App-Token-Lebenszyklus per Passwort reauthentifizieren und rekonfigurieren.

## Evidenzquellen

- Autorisierter Live-Test vom 2026-12-15 in Bitwarden: nur Feldpräsenz, Counts und Ergebniscodes dokumentiert.
- `docs/APP_TOKEN_EMPIRICAL_VERIFICATION.de.md`
- `docs/APP_TOKEN_PARITY_PLAN.de.md`
- `custom_components/zendure_cloud/client/api.py`
- `custom_components/zendure_cloud/config_flow.py`
- `custom_components/zendure_cloud/client/mqtt_live.py`
- `custom_components/zendure_cloud/coordinator.py`
- `custom_components/zendure_cloud/diagnostics.py`
