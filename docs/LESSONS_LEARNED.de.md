# Lessons learned

> Deutsche Fassung · English primary: [LESSONS_LEARNED.md](LESSONS_LEARNED.md) · Français: [LESSONS_LEARNED.fr.md](LESSONS_LEARNED.fr.md) · Español: [LESSONS_LEARNED.es.md](LESSONS_LEARNED.es.md)

Stand: 01.01.2027.

## Projekterkenntnisse

| Erkenntnis | Problem | Präventivregel |
|---|---|---|
| Entfernten Transport nicht als aktuell dokumentieren | API-/Engineering-Seiten beschrieben MQTT noch nach Entfernung aus Code und Release. | Historische Abschnitte datieren und explizit aktuellen Implementierungsstand kennzeichnen; API/Engineering vor Release gegen Laufzeitdateien prüfen. |
| Live-Evidenz ist keine App-Evidenz | HA-Verfügbarkeit oder Live-Felder beweisen keinen Hersteller-App-Vergleich oder Cloud-Schreibzugriff. | `live`, `measured`, `derived`, `hypothesis`, `verified` und `unknown` klar trennen. |
| HEMS-off benötigt Fallback | Die App kann einen bekannten SolarFlow auslassen, wenn **Zum HEMS hinzufügen** deaktiviert ist. | Bekannte Geräte aus dem HA-Geräteregister wiederherstellen und reinen Direct-Detail-Fallback verwenden. |
| Ein Gerät darf nicht alle Geräte ausfällen lassen | Detailfehler können nur ein Modell oder einen Endpunkt betreffen. | Detailausnahmen je Gerät isolieren und Stale-Werte höchstens 120 s halten. |
| HACS-Bereitschaft braucht Live-Post-Readback | Grüner PR und Release beweisen weder Katalogeintrag noch Live-HACS-Stand. | Merge, Katalogeintrag, Manifest, installierte Version und Entitätengesundheit nach Veröffentlichung prüfen. |
| Öffentlicher Text wird stale | README und NEXT_STEPS enthielten Aussagen vor HACS-Merge oder Release. | Datierte Status-Nachträge ergänzen und aktuelle Doku nach externen Ereignissen sofort aktualisieren. |
| Secrets dürfen nicht in Berichte | Diagnostics, Logs oder Berichte können Konten/Gerätekennungen offenlegen. | Entry-Daten und Kennungen redigieren; Fundort statt Secrets dokumentieren. |
| Entity IDs sind Produktkompatibilität | Schlüsselumbenennung ändert Unique IDs und kann Historie verwaisen. | Entity Keys nie umbenennen; nur Anzeigenamen oder Übersetzungen ändern. |
| Energy-Totals brauchen Invalid-Datenhandling | Beschädigte `.storage`-Daten dürfen keinen falschen Zählerlauf erzeugen oder Setup abbrechen lassen. | Bei ungültigem Zustand warnen und auf leere Totals zurücksetzen, danach ab erstem gültigen Wert zählen. |

## Archivierter Vorgänger und Developer-Route

- Vor `zendure_cloud` gab es das lokale Projekt `Zendure-HAOS`. Es kombinierte Konto-/Passwort-Analysen mit einem öffentlichen Developer-Route-Prototyp für MQTT-Zugriff und enthielt Windows-/PowerShell-Mitschriftwerkzeuge. Es war keine Home-Assistant-Integration und wird nicht mehr gepflegt.
- Die Developer-Route eignete sich nicht als Projektbasis: In den Testzeiträumen kamen keine brauchbaren SolarFlow-/D0-MQTT-Daten an, und Developer-Credentials wurden außerhalb des Repositorys verwahrt. Rohmitschnitte, Seriennummern und Zugangsdaten wurden weder in `zendure_cloud` noch in diese Dokumentation übernommen.
- `zendure_cloud_ro` wurde durch `zendure_cloud` abgelöst. Die aktuelle Integration nutzt signiertes HTTPS-Polling, geschwärzte Diagnosen und rein lesende HEMS-/D0-/SolarFlow-Erkennung. Im aktuellen Repository gibt es keinen MQTT-Live-Feed, keine Developer-Credentials, keinen Keyring-Pfad, kein Publish und keinen Geräte-Write-Pfad.
- Vorgänger-Lehren bleiben: Protokollevidenz von Live-HA-Evidenz trennen, Transportwechsel isolieren, altes Verhalten nur datiert als Historie erhalten und niemals Zugangsdaten oder Rohmitschnitte in öffentlichen Repositories aufbewahren.


- HACS-Default-Katalog-PR `#16805` am 01.01.2027 gemergt.
- `v2.1.0` nutzt ausschließlich HTTPS-Cloud-Polling.
- Live-HEMS-off-Prüfung hielt am 01.01.2027 55/55 Entitäten über mehr als 14 Stunden verfügbar.
- HEMS-Limits im Live-Readback `1200 W`, `800 W` und `63 A`.
- Bei der HEMS-off-Prüfung wurde keine Cloud-Schreibanfrage und keine MQTT-Verbindung verwendet.

## Offene Fragen

- Unabhängiger App-Vergleich für `outputPower`, `chargePower`, PV-Kanäle und Batterierichtung.
- Cloud-Schreibakzeptanz bleibt unbekannt; kein Schreib-Endpunkt ist implementiert.
- Shared-Device-Paging über die erste 50er-Seite ist nicht gemessen.
- Der HTTPS-only-24-Stunden-Soak bleibt offen und sollte nach Codeänderungen wiederholt werden.
