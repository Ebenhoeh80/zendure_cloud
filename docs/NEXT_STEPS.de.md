# Nächste sinnvolle Schritte

> Englische Primärfassung: [NEXT_STEPS.md](NEXT_STEPS.md) · Deutsche Fassung: [NEXT_STEPS.de.md](NEXT_STEPS.de.md)

Stand: 2026-12-17

## In 1.0.2 abgeschlossen

- Paho-Zertifikatskettenprüfung gegen die eingebettete Zendure-EMQ-RootCA nach dem separaten Host-Allowlist- und Ketten-Preflight durchgesetzt; der reine Verschlüsselungs-TLS-Fallback wurde entfernt.
- README-, SECURITY-, API-/Engineering-, Reifeprüfungs- und Roadmap-Statustexte mit dem verifizierten TLS-Verhalten synchronisiert.
- Windows-/WSL-Testablauf dokumentiert und den Dokumentationsindex ergänzt.

## Priorität 0 - Release-Nachbereitung

1. **1.0.2 auf einer laufenden HAOS-Instanz prüfen**
   - Eine bestehende Installation über HACS aktualisieren, Home Assistant neu starten und in den Diagnostics Version `1.0.2` bestätigen.
   - HEMS, MQTT-Reconnect, verifizierten TLS-Modus und Rollback auf `v1.0.1` prüfen.
   - Das Live-Ergebnis getrennt von der unit-getesteten Paho-Konfiguration dokumentieren.

2. **HACS-Katalog-PR pflegen**
   - [hacs/default#16528](https://github.com/hacs/default/pull/16528) als einzigen aktiven Einreichungs-PR behalten; Labelsetzung und HACS-Team-Review bleiben externe Freigabeschritte.
   - Die veraltete [hacs/default#16514](https://github.com/hacs/default/pull/16514) wurde am 2026-12-17 als Duplikat/alter Einreichungs-PR geschlossen; #16528 bleibt der einzige aktive Einreichungs-PR.
   - Einen öffentlichen PR nicht ohne ausdrückliche öffentliche Schreibfreigabe mergen oder schließen.

3. **HACS-Marketplace-Update abschließen**
   - Nach dem HACS-Katalog-Merge prüfen, dass 1.0.2 in HAOS Update/Marketplace sichtbar ist.
   - Direktinstallation, Update und Rollback prüfen.
   - Den aktiven HACS-PR mit erfolgreichen Workflow-Läufen und dem neuesten Release synchron halten.

## Priorität 1 - 1.0-Evidenz schließen

4. **Wiederholbare Live-Soak-Release-Prüfung durchführen**
   - `tools/live_soak.mjs` mit einer echten Config-Entry-ID verwenden.
   - Reload, MQTT-Ausfall/Reconnect, HTTP-401/Reauth, HEMS an/aus, Stale-Values und Geräteslöschung/-wiederhinzufügen abdecken.
   - Evidenz mit Datum und HAOS-Version speichern. Der 12-Zyklen-Lauf ist ein wiederholbarer Soak, kein Nachweis durchgehender 14-Tage-Uptime.

5. **Upgrade- und Migrationstest ergänzen**
   - `0.9.x -> 0.10.x -> 0.11.x -> 0.12.x -> 1.0.x` testen.
   - Legacy-App-Key, Unique IDs, Pack-Wachstum/-Schrumpfen und Duplikate prüfen.
   - Keine doppelte oder verwaiste Batterie-Pack-Entität nach Reload-/Restart-Zyklen.

6. **Unabhängige Messwerteevidenz schließen**
   - Akku-Lade-/Entladerichtung gegen die App prüfen.
   - PV2/PV4 bei Nicht-Null-Werten prüfen.
   - Batterie-Temperatur-Einheit verifizieren.
   - `todayEnergy` und Live `outputPower`/`chargePower` mit der App abgleichen.
   - Grid-Input in mindestens zwei Betriebsarten prüfen.

## Priorität 2 - Gold/Platinum verstärken

7. **Testabdeckung je Modul erhöhen**
   - Mehr als 95 % Coverage in jedem Modul, nicht nur 97 % im Client-Paket.
   - HAOS-/Migrationstests ergänzen, wo natives Windows-Python wegen `fcntl` WSL benötigt.

8. **Paho-Transport blockierende Ausführung ersetzen oder isolieren**
   - `aiomqtt` oder eine vollständig async MQTT-Implementierung evaluieren.
   - Klartext-Kompatibilität und verifiziertes TLS erhalten.
   - Das `async-dependency`-Platinum-Gate erst nach tatsächlicher async Transportimplementierung schließen.

9. **Übersetzungen von Muttersprachlern prüfen**
   - Deutsche, französische und spanische Endnutzertexte reviewen.
   - Technische Evidenzlabels sprachübergreifend konsistent halten.

10. **Historische und aktuelle Dokumentation getrennt halten**
    - Historische 0.12.0-/0.13.x-Aussagen ausdrücklich als historische Evidenz kennzeichnen.
    - Veraltete Reife-/Gate-Texte entfernen, wo sie dem aktuellen 1.0.2-Status widersprechen.
    - Englisch primär, Deutsch vollständig; Französisch und Spanisch strukturell parallel halten.

## Für öffentliche Schreibaktionen erforderliche Freigabe

Die folgenden Punkte sind externe Aktionen und bleiben von autonomer Codearbeit getrennt:

- HACS-PR-Labels setzen
- HACS-PR-Review anfordern
- HACS-PR mergen oder schließen
- Issue-Kommentare oder Labels setzen
- Releases oder Tags veröffentlichen
- Öffentliche Release-Kommentare
- GitHub-Branch-Protection ändern

## Rollback-Regel

Kein Tag veröffentlichen und keinen öffentlichen Zustand mergen, solange nicht:

- Ruff und Tests grün sind;
- Hassfest und HACS-Validierung grün sind;
- Manifestversion und Tag übereinstimmen;
- das Release-ZIP verifiziert ist;
- das vorherige Release für einen Rollback verfügbar bleibt.
