# Note-2-Plan zur Transport-Härtung (vorbereitet 2026-12-20, nicht angewendet)

> **Historische Evidenz:** Diese Seite dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen.

> Englische Fassung: [NOTE2_TRANSPORT_HARDENING_PLAN.md](NOTE2_TRANSPORT_HARDENING_PLAN.md). Dies ist ein Vorbereitungsdokument. Es wurden kein Code-, Tag-, Release-, Login- oder Geräteaktion ausgeführt.

## Best-Practice-Basis

- Home Assistant speichert Zugangsdaten von Integrationen grundsätzlich in Config Entries. Ein Klartext-Passwort in einem Config Entry ist deshalb **für sich allein kein Mangel** dieser Integration und darf nicht durch eine integrierungseigene Verschlüsselung „repariert“ werden. Maßgeblich sind: Password-Selector im Config Flow, kein Passwort in Entitätsattributen/Logs/Diagnostics, Reauth statt Geheimnisabfrage in Optionen und eine klare Doku zu Backup-Auswirkungen.
- Diese Punkte sind bereits umgesetzt: `config_flow.py:44-56` nutzt `TextSelectorType.PASSWORD`, `client/api.py` und `client/mqtt_live.py` setzen `repr=False` für Geheimnisfelder, und `diagnostics.py:13,35-39` schwärzt Konto, Passwort, App-Key, Unique ID und Titel.
- Der verbleibende Security-Note-3-Punkt betrifft daher den **Transport**, nicht die Credential-Speicherung: `client/mqtt_live.py:33-34,80` versucht zuerst Plain-TCP-Port `1883` vor TLS `8883`, und `client/mqtt_live.py:92` verwendet das Cloud-Token als MQTT-Client-ID. Das veröffentlichte Release 1.0.2 erzwingt die Kettenprüfung auf dem TLS-Pfad; Plain TCP bleibt aber ein impliziter Default.

## Vorgeschlagene Änderung (freigabepflichtig)

1. TLS-Pfad zum bevorzugten Default machen: zuerst `8883` mit gepinnter Kette versuchen; `1883` nur bei ausdrücklich gewählter Option „Plain MQTT“ mit Warnung in Optionsübersetzung und README.
2. Ketten-Pinning und Host-Allowlist-Preflight aus `v1.0.2` beibehalten; den reinen Verschlüsselungs-Fallback aus dem lokalen Vorab-Checkout nicht wieder einführen.
3. Token nur dann als MQTT-Client-ID verwenden, wenn der Broker es verlangt; dokumentieren, warum es kein Geheimnis ist, und sicherstellen, dass es nie in Diagnostics oder Logs erscheint.
4. Regressionstests für beide Pfade ergänzen: TLS bevorzugt, Plain TCP nur mit Opt-in, kein Geheimnis in Log-Ausgaben, Redaction unverändert.
5. Vor jedem neuen Tag Hassfest, HACS-Validierung, Tests, Coverage, Mypy und einen datierten, redigierten HAOS-Readback ausführen. `docs/RELEASE_PREFLIGHT.md` verwenden.

## Dateien und Evidenzanker

| Datei | Relevanz | Status |
|---|---|---|
| `custom_components/zendure_cloud/client/mqtt_live.py:33-34,80,88-92,247-260` | Portreihenfolge, Zugangsdaten, TLS-Zweig und lokaler `tls_verify`-Fallback | statisch belegt |
| `custom_components/zendure_cloud/config_flow.py:44-81,236-252` | Password-Selector, Optionen und Reload-Verhalten | statisch belegt |
| `custom_components/zendure_cloud/diagnostics.py:13,35-39` | Redaction-Menge | statisch belegt |
| `docs/RELEASE_STATUS_1_0_2.md` | Veröffentlichter vs. lokaler Stand | statisch belegt |
| `docs/RELEASE_PREFLIGHT.md` | Gates vor dem Taggen | vorbereitet, nicht ausgeführt |

## Warum hier nicht angewendet

Eine Änderung des Transport-Defaults kann die Verbindung auf einer bestehenden HAOS-Installation verändern. Das ist eine funktionale Änderung und benötigt ausdrückliche Freigabe sowie einen Live-Readback. Dieses Dokument hält Ziel und Rollback-Grenze fest: drei geänderte Quelldateien bei verweigerter Freigabe aus `HEAD` wiederherstellen; der dirty Doku-Branch bleibt unangetastet.

## Quellen

- Lokaler Code-Readback 2026-12-20; veröffentlichte Release-Notes zu `v1.0.2`; `docs/RELEASE_STATUS_1_0_2.md`.
- `reports/Qualitaetsaudit_HA-Integrationen_2026-12-20.md` und `reports/Qualitaetsanhebung_HA-Integrationen_Note2_HACS_2026-12-20.md`.
