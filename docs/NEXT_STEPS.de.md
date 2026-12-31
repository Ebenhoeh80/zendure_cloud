# Nächste sinnvolle Schritte

> Englische Primärfassung: [NEXT_STEPS.md](NEXT_STEPS.md) · Deutsche Fassung: [NEXT_STEPS.de.md](NEXT_STEPS.de.md)

Stand: 31.12.2026

## Aktueller Stand

- Release `2.0.0` hat den MQTT-Live-Feed, den HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w` / `sf_charge_power_w` nach Maintainer-Review entfernt: Das Broker-Zertifikat hat kein öffentliches DNS-SAN, daher ist eine verifizierte Hostnamenprüfung nicht möglich. Die Integration nutzt ausschließlich HTTPS-Cloud-Abfragen, hat keine Laufzeit-Abhängigkeit von Drittanbietern und behält `iot_class: cloud_polling`.
- PR #36 (Merge-Commit `266477b`) hat `sf_output_power_w` und `sf_charge_power_w` aus HTTPS-Detailfeldern (`outputPower`/`chargePower`) als `hypothesis`-Diagnosesensoren wiederhergestellt und drei rein lesende HEMS-Sensoren auf einem separaten HEMS-Gerät ergänzt: `hems_charge_limit_w`, `hems_discharge_limit_w` und `hems_current_limit_a` aus `hems/system/detail`. `sf_hems_active` bleibt entfernt, weil kein bestätigtes HTTPS-Äquivalent existiert.
- Release-Metadaten-PR #37 bereitet `2.1.0` in Manifest, allen vier Changelogs, READMEs, `info.*` und `quality_scale.yaml` vor.
- Das Live-Gate für den exakten Laufzeitkandidaten (`cf80397`, 20 übereinstimmende Textdateien) war am 31.12.2026 nach dem vollständigen HAOS-Backup `ffe997a9` erfolgreich: Entry `loaded`, 55 Entitäten und 0 unavailable, HEMS-Werte `1200 W` / `800 W` / `63 A` mit `verified`, Reload stabil, Diagnostics `issues: []`, `last_update_success: true`, keine Zendure-Fehler im Systemlog. Die beiden wiederhergestellten SolarFlow-Sensoren sind mit `0.0` und `hypothesis` vorhanden; bestehende Registry-Einträge blieben aktiviert und sollten nicht für Automationen genutzt werden.
- Bestehende per Cloud abgefragte Entitäten, Gerätesuche, Reauth-Reparatur, dynamische Geräte, Migration und Diagnostics bleiben erhalten und sind regressionsabgedeckt. Entfernte Entitäten können bei Upgrades verwaiste Entity-Registry-Einträge hinterlassen; sie können manuell gelöscht werden. Dies ist in den READMEs dokumentiert.
- Der kanonische HACS-Default-Katalog-PR #16805 bleibt offen mit `CHANGES_REQUESTED`; der Maintainer-Merge ist extern.

## Priorität 0 - Release 2.1.0 abschließen

1. Release-Metadaten-PR #37 nach grünem CI und finaler Gremium-Bestätigung mergen, dann `v2.1.0` auf dem `main`-Merge-Commit taggen.
2. Nach der Veröffentlichung durch den Tag-Workflow über HACS aktualisieren, Home Assistant neu starten und Version `2.1.0`, die 55 Entitäten, HEMS-Werte, Reload-Stabilität und Diagnostics readbacken.
3. Den Rollback-Pfad auf `v2.0.0` und das vollständige Backup `ffe997a9` bis zum Abschluss des Post-Release-Readbacks bereithalten.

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
