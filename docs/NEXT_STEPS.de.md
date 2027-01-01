# Nächste sinnvolle Schritte

> Deutsche Fassung · Englische Primärfassung: [NEXT_STEPS.md](NEXT_STEPS.md)

Stand: 01.01.2027

## Aktueller Stand

- `v2.1.0` ist das aktuelle veröffentlichte Release. Es nutzt ausschließlich HTTPS-Cloud-Polling: kein MQTT-Transport, kein Publish-Pfad und kein Geräteschreibpfad.
- Der HACS-Default-Katalog-PR [`hacs/default#16805`](https://github.com/hacs/default/pull/16805) wurde am 01.01.2027 genehmigt und gemergt (Merge `52c99dba44f8c54bb87c7634969c398baf586a17`). Das Repository ist jetzt im Default-Katalog; HACS-Installationen benötigen gegebenenfalls einen Katalog-Refresh.
- Live-HAOS-Nachweis am 01.01.2027: Entry geladen, Manifest `2.1.0`, HACS installiert `v2.1.0`, 55/55 Entitäten verfügbar, Health `ok`, Diagnostics `issues: []`, HEMS `1200/800/63`, 0 Zendure-Systemlog-Einträge und 0 Reparaturen.
- Die HEMS-off-Liveprüfung hielt die Integration über mehr als 14 Stunden stabil, während der App-Schalter deaktiviert war. Der App-Schalter ist eine Nutzerangabe; der HA-Readback belegt den HTTPS-Fallback.
- Bestehende Regressionstests decken HEMS-Limits, HEMS-off-Direct-Polling, dynamische Geräte, Ausfälle, Reauthentisierung und Hypothesen-Defaults ab.

## Priorität 0 — akzeptierten Zustand schützen

1. HACS-Katalog-Merge und Live-Installationsnachweis im Projektbericht halten.
2. Kein Patch-Release ohne Code- oder Security-Änderung. HACS-Aufnahme rechtfertigt kein Release ohne Gate.
3. `v2.1.0`-Release-Asset, SHA-256 und HAOS-Rollback-Evidenz erhalten.

## Priorität 1 — offene Evidenzlücken schließen

4. **Unabhängiger 24-Stunden-HTTPS-Soak**
   - HEMS-off und HEMS-on in wiederholbaren Läufen prüfen.
   - Reload, Cloud-Ausfall, HTTP-401/Reauth und Direct-Device-Fallback abdecken.
   - Redigierte Daten und datierte Evidenz erhalten.

5. **App-Feldvergleiche**
   - `outputPower`/`chargePower`, Batterierichtung, PV2/PV4 bei Nicht-Null-Werten, `todayEnergy`, Temperatureinheiten und Netzbetriebsarten unabhängig vergleichen.
   - `hypothesis` bis zu belastbarer Evidenz behalten.

6. **Options-Härtung**
   - Fehlformatierte gespeicherte Pollintervalle auf 60 Sekunden zurücksetzen.
   - Regressionstest für ungültige Altwerte ergänzen.

7. **API-Vertrag vervollständigen**
   - [API.de.md](API.de.md), [ENGINEERING.de.md](ENGINEERING.de.md), Feldklassifikation und Übersetzungen synchron halten.
   - Historische MQTT-Aussagen nur als historisch kennzeichnen.

## Priorität 2 — Gold/Platinum verstärken

8. Integrations-/Client-Coverage mindestens 95 % halten.
9. Deutsche, französische und spanische Endnutzertexte nach Möglichkeit muttersprachlich reviewen.
10. Einen redigierten öffentlichen API-Vertragstest gegen Endpunktentfernung oder neue undokumentierte Schreibmethoden ergänzen.

## Öffentliche Schreibaktionen und Releases

Öffentliche PR-/Issue-Kommentare, Merges, Tags und Releases folgen den Projektfreigaben. Ein Release benötigt Vier-Perspektiven-Gremium, Live-Gate und Rollback-Evidenz. Reine Doku-PRs können unter bestehender Public-Write-Freigabe nach grünen Checks und Live-Pre-/Post-Readback erfolgen.

## Rollback-Regel

Kein öffentlicher Code-Release bis Code, Tests, Hassfest, HACS-Validierung, Manifest-/Tag-Konsistenz, Release-ZIP und Rollback-Evidenz grün sind.
