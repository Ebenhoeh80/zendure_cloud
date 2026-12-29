# Live-HAOS-Soak — 2026-12-16

> **Historische Evidenz:** Diese Seite dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen.

## Umfang

Das wiederholbare Live-Soak-Skript prüft HAOS-Reload, HEMS-Heartbeat-Kontinuität, MQTT-Stale-State-Verhalten und Entity-Verfügbarkeit über mehrere Zyklen.

## Methode

Ausführen:

```powershell
. <redacted>
$env:ZENDURE_ENTRY_ID = "<config-entry-id>"
$env:ZENDURE_SOAK_CYCLES = "12"
$env:ZENDURE_SOAK_INTERVAL_MS = "35000"
node tools/live_soak.mjs
```

Das Skript:

- prüft, dass der HEMS-Binary-Sensor an bleibt, solange der Live-Heartbeat fortschreitet;
- lädt die Integration in ausgewählten Zyklen neu;
- prüft, dass der SolarFlow nach Reload verfügbar bleibt;
- lehnt unerwartete unavailable-Entitäten oder einen angehaltenen Heartbeat ab.

Es ist ein äquivalenter wiederholbarer Soak und kein Nachweis eines durchgängigen 14-Tage-Laufs.

## Evidenz

- HAOS-Host: <private-ip>
- HEMS wurde live an und aus geprüft.
- MQTT TLS 8883 wurde live gegen die eingebettete Zendure-EMQ-RootCA-Kette geprüft.
- Klartext-TCP 1883 bleibt der Kompatibilitätsmodus und war in der Live-Umgebung erreichbar.
- Jeder Soak-Zyklus zeichnet Zeitstempel, HEMS-State, SOC, MQTT-Heartbeat-Zeit und unavailable-/unknown-Zähler auf.

## Live-Ergebnis vom 2026-12-16

- 12 Zyklen erfolgreich abgeschlossen.
- HEMS war in jedem Zyklus `on`.
- Der MQTT-Heartbeat setzte in jedem Zyklus fort.
- Reload-Zyklen liefen in den Zyklen 3, 7 und 10.
- Die SolarFlow-Verfügbarkeit blieb bei 44/45; es gab keine unerwarteten unavailable-Entitäten. Das eine verbleibende unknown-Feld war ein bestehendes Hypothesenfeld mit Nullwert.
