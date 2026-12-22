# Nächste sinnvolle Schritte

> Englische Primärfassung: [NEXT_STEPS.md](NEXT_STEPS.md) · Deutsche Fassung: [NEXT_STEPS.de.md](NEXT_STEPS.de.md)

Stand: 22.12.2026

## Priorität 0 — Releaseweg abschließen

1. **Verified-TLS-/Dokumentationsbranch zusammenführen**
   - Branch: `docs/public-readme-gold`
   - Enthält Paho-/TLS-Chain-Korrektur, README-Bereinigung, Security-/Dokumentationsabgleich und MQTT-Regressiontests.
   - Vor Zusammenführung oder Veröffentlichung die Manifestversion auf `1.0.2` erhöhen.
   - Ruff, mypy, Client-Suite, soweit verfügbar HAOS-Suite, Hassfest und HACS-Validierung ausführen.

2. **v1.0.2 veröffentlichen**
   - `CHANGELOG.md` und alle übersetzten Changelogs aktualisieren.
   - Den vollständigen Release-Workflow ausführen.
   - Release-ZIP, Manifestversion und Live-Update-Entity verifizieren.
   - Kein Release bei fehlgeschlagenem CI-Gate.

3. **HACS-Katalog-PR bereinigen**
   - [hacs/default#16528](https://github.com/hacs/default/pull/16528) als einzigen aktiven Einreichungs-PR behalten.
   - Erforderliche HACS-Labels setzen und HACS-Team-Review einholen.
   - Die veraltete [hacs/default#16514](https://github.com/hacs/default/pull/16514) schließen oder als nicht mehr aktiv dokumentieren.
   - Einen öffentlichen PR nicht ohne ausdrückliche öffentliche Schreibfreigabe mergen oder schließen.

## Priorität 1 — 1.0-Evidenz schließen

4. **Wiederholbaren Live-Soak durchführen**
   - `tools/live_soak.mjs` mit einer echten Config-Entry-ID verwenden.
   - Reload, MQTT-Ausfall/Reconnect, HTTP-401/Reauth, HEMS an/aus, Stale-Values und Geräteslöschung/-wiederhinzufügen abdecken.
   - Evidenz mit Datum und HAOS-Version dokumentieren. Der 12-Zyklen-Lauf ist ein wiederholbarer Soak, kein Nachweis durchgehender 14-Tage-Uptime.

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

7. **HACS-Marketplace-Update abschließen**
   - Nach HACS-Merge 1.0.2 in HAOS Update/Marketplace sichtbar machen.
   - Direktinstallation, Update und Rollback prüfen.
   - HACS-PR-Beschreibung mit erfolgreichen Workflows und neuestem Release synchron halten.

8. **D0-Leseevidenz und HEMS-Steuerungsplan ausführen**
    - [DAILY_PLAN.de.md](DAILY_PLAN.de.md) Tage 1–6 für Konto-Cloud, passives MQTT und lokale Lesekanäle verwenden.
    - An Tag 7–8 HEMS sowie Modell-/Firmware-Evidenz ohne Geräteschreibzugriffe erfassen.
    - An Tag 9–14 eine ausdrückliche Besitzerfreigabe vor Canary-Arbeiten mit `socSet`, `minSoc` oder `inverseMaxPower` verlangen.
    - Keine D0-Schreibschicht oder unabhängigen Steuerungen für abgelehnte Felder einführen.

## Priorität 2 — Gold/Platinum verstärken

9. **Testabdeckung je Modul erhöhen**
   - Mehr als 95 % Coverage in jedem Modul, nicht nur 97 % im Client-Paket.
   - HAOS-/Migrationstests ergänzen, wo natives Windows-Python wegen `fcntl` WSL benötigt.

10. **Paho-Transport oder Async-Implementierung prüfen**
   - `aiomqtt` oder eine vollständig async MQTT-Implementierung evaluieren.
   - Klartext-Kompatibilität und verifiziertes TLS erhalten.
   - Das `async-dependency`-Platinum-Gate erst nach tatsächlicher async Transportimplementierung schließen.

11. **Übersetzungen von Muttersprachlern prüfen**
    - Deutsche, französische und spanische Endnutzertexte reviewen.
    - Technische Evidenzlabels sprachübergreifend konsistent halten.

12. **Verbleibende öffentliche Dokumentationswidersprüche schließen**
    - Historische 0.12.0-/0.13.x-Aussagen ausdrücklich als historische Evidenz kennzeichnen.
    - Veraltete Reife-/Gate-Texte nach 1.0.1/1.0.2 entfernen.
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
- HEMS und MQTT live weiterhin verfügbar sind;
- das vorherige Release für einen Rollback verfügbar bleibt.
