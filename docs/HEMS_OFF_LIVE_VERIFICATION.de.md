# Live-Verifikation bei deaktiviertem HEMS

> English primary version: [HEMS_OFF_LIVE_VERIFICATION.md](HEMS_OFF_LIVE_VERIFICATION.md) · Deutsche Fassung: [HEMS_OFF_LIVE_VERIFICATION.de.md](HEMS_OFF_LIVE_VERIFICATION.de.md)

Diese Seite trennt zwei datierte Live-Verifikationen. Der Eintrag vom 2026-12-16 ist historische Evidenz aus der MQTT-Zeit; der Eintrag vom 2027-01-01 prüft die veröffentlichte HTTPS-only-Integration erneut.

## Live-Nachprüfung — 01.01.2027 (v2.1.0, nur HTTPS)

### Aufbau und Änderung

- Live-HAOS-Instanz mit Home Assistant Core 2026.12.4 und Integration `zendure_cloud` v2.1.0 aus HACS (`installed_version` und `available_version` beide `v2.1.0`, `pending_upgrade: false`; Manifest-Version `2.1.0`, `iot_class: cloud_polling`).
- Der Besitzer hat den HEMS-Schalter für das Gerät in der originalen Zendure-App deaktiviert. Diese Änderung in der App ist eine Nutzerangabe; das Home-Assistant-Ergebnis wurde per rein lesendem Live-Readback am 31.12.2026 um 10:43 CET und erneut am 01.01.2027 um 01:31 CET verifiziert. Für diese Nachprüfung gab es keinen direkten Cloud-Login und keine Schreibanfrage.

### Ergebnis

- Konfigurationseintrag `loaded`; Health `ok`; Diagnostics `issues: []` und `last_update_success: true`.
- Alle 55 Zendure-Cloud-Entitäten waren in beiden Readbacks verfügbar: 0 waren `unavailable` oder `unknown`, und in der Entitätenliste war keine Entität deaktiviert.
- HEMS-Gerät: Die drei rein lesenden Sensoren blieben verfügbar mit `hems_charge_limit_w = 1200 W`, `hems_discharge_limit_w = 800 W` und `hems_current_limit_a = 63 A` (`evidence_status: verified`). Die Zustandszeitstempel blieben bei 31.12.2026 10:34 CET, weil sich die Werte nicht änderten; `last_reported` wurde jedoch im späteren Readback am 01.01.2027 um 01:31 CET aktualisiert. Da die Haltegrenze des Coordinators höchstens 120 s beträgt, zeigen mehr als 14 Stunden durchgehende Verfügbarkeit mit aktualisierten Meldungen, dass das Polling von `hems/system/detail` weiterhin erfolgreich war; es handelte sich nicht um veraltete gehaltene Werte.
- SolarFlow 800 Pro2 und Smart Meter D0 blieben verfügbar. Batterieleistung des SolarFlow und Zählerleistung änderten sich zwischen den beiden Readbacks, und ihre Zustandsmeldungen wurden am 01.01.2027 um 01:31 CET aktualisiert.
- `hems/system/list` und `hems/system/detail` lieferten die HEMS-Limitwerte weiterhin, während der HEMS-Schalter je Gerät deaktiviert war. Die Discovery-Lücke in Konto-/Heimsystemlisten und der Geräteregister-Fallback für SolarFlow gelten weiterhin, wie im historischen Abschnitt und in [API.de.md](API.de.md#8-geteilter-zugang) beschrieben.
- Systemlog: 0 `zendure`-Einträge. Fehlerlog: 0 passende Zendure-Probleme im Fenster 31.12.2026 15:00 CET bis 01.01.2027 01:31 CET. Die frühere Prüfung um 10:44 CET zeigte nur die Standardwarnung von `homeassistant.loader` für Custom Integrations.
- Der HEMS-Binärsensor `sf_hems_active` fehlt weiterhin; das bleibt beabsichtigt, weil kein HTTPS-Äquivalent bestätigt ist. Die wiederhergestellten Hypothesensensoren `sf_output_power_w` und `sf_charge_power_w` waren mit `0.0` und `hypothesis` verfügbar.

### Umfang und Grenzen

- Ausschließlich lesend: Die Integration ruft weiterhin keinen Schreib-Endpunkt auf und bietet keinen Steuerungsdienst an. Mögliche künftige SolarFlow-Schreibkandidaten werden in [CONTROL_SCOPE.de.md](CONTROL_SCOPE.de.md) geprüft; es wurde kein Schreibtest ausgeführt.
- Evidenzstufen: Verfügbarkeit, Werte, Diagnostics, Manifest-/HACS-Versionen und Logs auf HA-Seite sind live verifiziert. Der Schalter in der App ist eine Nutzerangabe. Das Verhalten der Cloud-Endpunkte ist aus dem Coordinator-Code plus Live-Readback abgeleitet, nicht aus einem direkten API-Mitschnitt.

## Historische Verifikation — 16.12.2026

> **Historische Evidenz:** Dieser Abschnitt dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen.

### Ergebnis

Die Live-Verifikation auf HAOS mit deaktiviertem **Zum HEMS hinzufügen** ist positiv:

- Vor dem Fix: 44 von 44 SolarFlow-Entitäten waren `unavailable`.
- Nach dem Fix und einem finalen Core-Neustart: 42 von 44 SolarFlow-Entitäten waren verfügbar und lieferten Werte.
- Die zwei verbleibenden nicht verfügbaren Entitäten sind MQTT-only-Sensoren:
  - Ausgangsleistung, MQTT
  - Ladeleistung, MQTT

Die Smart-Meter-D0-Entitäten waren durchgehend verfügbar.

### Ursache

Die Zendure-Konto-/Geräte-Discovery-Liste lässt einen zuvor bekannten SolarFlow aus, wenn HEMS in der App deaktiviert ist. Die Integration verwendete diese Liste als einzige Quelle der unterstützten Geräte-ID und übersprang dadurch den rein lesenden SolarFlow-Detail-Endpunkt.

Der direkte Detail-Endpunkt funktionierte weiterhin. Er lieferte auch bei deaktiviertem HEMS den vollständigen SolarFlow-Payload; die HTTP-/Detailwerte gingen nicht verloren.

### Fix

Der Coordinator:

1. behält bekannte unterstützte Geräterefs im Speicher,
2. stellt bestehende unterstützte Geräte nach einem Reload oder Neustart aus dem Home-Assistant-Geräteregister wieder her,
3. führt sie mit der aktuellen Cloud-Geräteliste zusammen,
4. fragt den rein lesenden Detail-Endpunkt direkt über die Geräte-ID ab, auch wenn die Discovery den Geräte-Eintrag auslässt,
5. behält die bestehende Haltezeit von 120 Sekunden bei Detailfehlern bei.

Es wurden keine Schreiboperationen, Geräteeinstellungen, MQTT-Publishes oder Steuerbefehle ergänzt.

### Evidenz

- HAOS-Snapshot vor der Live-Änderung: Backup `451eb2c5`.
- Live-Snapshot mit deaktiviertem HEMS vor dem finalen Sync: 44 SolarFlow-Entitäten unavailable, 9 Meter-Entitäten verfügbar.
- Live-Diagnose nach dem Reload: bekannte SolarFlow- und Smart-Meter-ID wurden im direkten Abruf abgefragt.
- Live-Diagnose: Der SolarFlow-Detail-Payload enthielt die gemappten Messfelder für SOC, Leistung, Spannung, Packdaten sowie PV/Netz/Haus.
- Finaler Live-Wert: `sf_soc_percent=9.0 %`, Akkuspannung `46.1 V`, Gesamtleistung des Smart Meter `447 W`.
- HEMS-Binärsensor live verifiziert nach dem finalen Core-Neustart: `binary_sensor.solarflow_800_pro2_hems_aktiv` gehört zum SolarFlow-Gerät und zeigt bei deaktiviertem „Zum HEMS hinzufügen“ den Zustand `off`. Eindeutige ID: `535577_sf_hems_active`.
- HEMS-Aktivierung live verifiziert am 2026-12-16 um 10:05:14 CET: dieselbe Entität wechselte auf `on`, nachdem Zendure den MQTT-Heartbeat `properties/energy` gesendet hatte. Die gehärtete Implementierung verwendet ausschließlich diesen Heartbeat für 60 Sekunden und kein dauerhaftes `hemsShareFlag` als Fallback.

### Verifikation

- Reine Client-Tests: `124 passed`.
- Ruff: bestanden.
- Live HAOS: HEMS aus, finaler Core-Neustart, 42 von 44 SolarFlow-Entitäten verfügbar.
- Verbleibender Status: Zwei MQTT-only-Entitäten unavailable; das ist erwartbar, solange der MQTT-Broker-/Live-Feed keine Werte liefert.
