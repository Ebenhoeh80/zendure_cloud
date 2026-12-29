# Live-Verifikation bei deaktiviertem HEMS — 2026-12-16

> **Historische Evidenz:** Diese Seite dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen.

> English primary version: [HEMS_OFF_LIVE_VERIFICATION.md](HEMS_OFF_LIVE_VERIFICATION.md) · Deutsche Fassung: [HEMS_OFF_LIVE_VERIFICATION.de.md](HEMS_OFF_LIVE_VERIFICATION.de.md)

## Ergebnis

Die Live-Verifikation auf HAOS mit deaktiviertem **Zum HEMS hinzufügen** ist positiv:

- Vor dem Fix: 44 von 44 SolarFlow-Entitäten waren `unavailable`.
- Nach dem Fix und einem finalen Core-Neustart: 42 von 44 SolarFlow-Entitäten waren verfügbar und lieferten Werte.
- Die zwei verbleibenden nicht verfügbaren Entitäten sind MQTT-only-Sensoren:
  - Ausgangsleistung, MQTT
  - Ladeleistung, MQTT

Die Smart-Meter-D0-Entitäten waren durchgehend verfügbar.

## Ursache

Die Zendure-Konto-/Geräte-Discovery-Liste lässt einen zuvor bekannten SolarFlow aus, wenn HEMS in der App deaktiviert ist. Die Integration verwendete diese Liste als einzige Quelle der unterstützten Geräte-ID und übersprang dadurch den rein lesenden SolarFlow-Detail-Endpunkt.

Der direkte Detail-Endpunkt funktionierte weiterhin. Er lieferte auch bei deaktiviertem HEMS den vollständigen SolarFlow-Payload; die HTTP-/Detailwerte gingen nicht verloren.

## Fix

Der Coordinator:

1. behält bekannte unterstützte Geräterefs im Speicher,
2. stellt bestehende unterstützte Geräte nach einem Reload oder Neustart aus dem Home-Assistant-Geräteregister wieder her,
3. führt sie mit der aktuellen Cloud-Geräteliste zusammen,
4. fragt den rein lesenden Detail-Endpunkt direkt über die Geräte-ID ab, auch wenn die Discovery den Geräte-Eintrag auslässt,
5. behält die bestehende Haltezeit von 120 Sekunden bei Detailfehlern bei.

Es wurden keine Schreiboperationen, Geräteeinstellungen, MQTT-Publishes oder Steuerbefehle ergänzt.

## Evidenz

- HAOS-Snapshot vor der Live-Änderung: Backup `451eb2c5`.
- Live-Snapshot mit deaktiviertem HEMS vor dem finalen Sync: 44 SolarFlow-Entitäten unavailable, 9 Meter-Entitäten verfügbar.
- Live-Diagnose nach dem Reload: bekannte SolarFlow- und Smart-Meter-ID wurden im direkten Abruf abgefragt.
- Live-Diagnose: Der SolarFlow-Detail-Payload enthielt die gemappten Messfelder für SOC, Leistung, Spannung, Packdaten sowie PV/Netz/Haus.
- Finaler Live-Wert: `sf_soc_percent=9.0 %`, Akkuspannung `46.1 V`, Gesamtleistung des Smart Meter `447 W`.
- HEMS-Binärsensor live verifiziert nach dem finalen Core-Neustart: `binary_sensor.solarflow_800_pro2_hems_aktiv` gehört zum SolarFlow-Gerät und zeigt bei deaktiviertem „Zum HEMS hinzufügen“ den Zustand `off`. Eindeutige ID: `535577_sf_hems_active`.
- HEMS-Aktivierung live verifiziert am 2026-12-16 um 10:05:14 CET: dieselbe Entität wechselte auf `on`, nachdem Zendure den MQTT-Heartbeat `properties/energy` gesendet hatte. Die gehärtete Implementierung verwendet ausschließlich diesen Heartbeat für 60 Sekunden und kein dauerhaftes `hemsShareFlag` als Fallback.

## Verifikation

- Reine Client-Tests: `124 passed`.
- Ruff: bestanden.
- Live HAOS: HEMS aus, finaler Core-Neustart, 42 von 44 SolarFlow-Entitäten verfügbar.
- Verbleibender Status: Zwei MQTT-only-Entitäten unavailable; das ist erwartbar, solange der MQTT-Broker-/Live-Feed keine Werte liefert.
