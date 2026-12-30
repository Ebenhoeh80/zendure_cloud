# Nächste sinnvolle Schritte

> Englische Primärfassung: [NEXT_STEPS.md](NEXT_STEPS.md) · Deutsche Fassung: [NEXT_STEPS.de.md](NEXT_STEPS.de.md)

Stand: 30.12.2026

## Aktueller Stand

- Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w` / `sf_charge_power_w` wurden nach Maintainer-Review entfernt: Das Broker-Zertifikat hat kein öffentliches DNS-SAN, daher ist eine verifizierte Hostnamenprüfung nicht möglich. Die Integration nutzt ausschließlich HTTPS-Cloud-Abfragen, hat keine Laufzeit-Abhängigkeit von Drittanbietern und behält `iot_class: cloud_polling`.
- Bestehende per Cloud abgefragte Entitäten, Gerätesuche, Reauth-Reparatur, dynamische Geräte, Migration und Diagnostics bleiben erhalten und sind regressionsabgedeckt.
- Entfernte Entitäten können bei Upgrades verwaiste Entity-Registry-Einträge hinterlassen; sie können manuell gelöscht werden. Dies ist in den READMEs dokumentiert.
- Die Polling-only-Änderung ist über PR #33 auf `main` gemergt (Merge-Commit `8c7c8d6`); alle lokalen und CI-Prüfungen auf dem exakten Baum sind grün. Der HACS-Default-Katalog-PR #16805 erhielt am 30.12.2026 die Review-Antwort mit Live-Post-Readback.

## Priorität 0 — Live-Gate vor jedem Release schließen

1. Das Release im Entwurfsstatus halten: Das Vier-Perspektiven-Gremium vom 30.12.2026 empfiehlt, Tag/Release zurückzuhalten, bis ein datierter Live-HAOS-Readback des Polling-only-Kandidaten vorliegt.
2. Keinen Tag und kein Release erstellen, solange dieser Live-Readback nicht abgeschlossen ist und kein frisches Gremium den exakten Release-Commit freigibt.
3. `RELEASING.md` folgen: Das Entfernen von MQTT-Feed und Entitäten ist eine inkompatible Änderung, daher muss die Release-Version Semantic Versioning folgen (Major-Kandidat) und alle lokalisierten Changelog-, README-, `info.md`- und Doku-Fassungen müssen vor dem Tag abgeglichen sein.

## Priorität 1 — offene Evidenz-Gates schließen

4. **Live-HAOS-Readback und Soak**
   - `tools/live_soak.mjs` mit einer echten Config-Entry-ID auf dem Kandidaten-Build verwenden.
   - Reload, Cloud-Ausfälle, HTTP-401/Reauth, Stale-Values und Geräteslöschung/-wiederhinzufügen abdecken.
   - Datum, HAOS-Version und redigierte Ergebnisse festhalten. Die historische Evidenz vom 2026-12-16 betraf den früheren MQTT-Build.

5. **Upgrade- und Migrationstest**
   - `0.9.x -> ... -> 1.0.x`-Upgrades, Legacy-App-Key, Unique IDs sowie Pack-Wachstum/-Schrumpfen prüfen.
   - Keine doppelte oder verwaiste Batterie-Pack-Entität nach Reload-/Restart-Zyklen.

6. **Unabhängige Messwerteevidenz**
   - Akku-Lade-/Entladerichtung, PV2/PV4 bei Nicht-Null-Werten, Batterie-Temperatur-Einheit, `todayEnergy` und Grid-Input-Betriebsarten mit der App abgleichen.

7. **HACS-Marketplace-Verifikation**
   - Nach dem Merge des Katalog-PRs Discovery, Update und Rollback in HAOS prüfen.

## Priorität 2 — Gold/Platinum verstärken

8. **Coverage je Modul**
   - Die 95-%-Coverage-Gates für Integrations- und Client-Paket grün halten.

9. **Übersetzungen von Muttersprachlern prüfen**
   - Deutsche, französische und spanische Endnutzertexte reviewen und technische Evidenzlabels konsistent halten.

## Öffentliche Schreibaktionen

Öffentliche PR-/Issue-Kommentare, Labels, Review-Anfragen, Merges und Releases folgen den risikobasierten Freigaberegeln des Projekts und erfordern Live-Pre-Check sowie Post-Action-Readback. Tags und Releases erfordern zusätzlich das Vier-Perspektiven-Gremium.

## Rollback-Regel

Kein Tag veröffentlichen und keinen öffentlichen Zustand mergen, solange nicht Ruff, Tests, Hassfest und HACS-Validierung grün sind, Manifestversion und Tag übereinstimmen, das Release-ZIP verifiziert ist und das vorherige Release für einen Rollback verfügbar bleibt.
