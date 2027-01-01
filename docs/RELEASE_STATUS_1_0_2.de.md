# 1.0.2-Release-Status — 2026-12-20

> **Historische Evidenz:** Diese Seite dokumentiert den Stand zum ursprünglichen Datum. Der MQTT-Live-Feed, der HEMS-Binärsensor und die reinen Live-Entitäten `sf_output_power_w`/`sf_charge_power_w` wurden am 2026-12-29 entfernt; die Integration nutzt jetzt ausschließlich HTTPS-Cloud-Abfragen.
>
> **Status-Nachtrag 01.01.2027:** Der HACS-PR `hacs/default#16805` wurde als Merge-Commit `52c99dba44f8c54bb87c7634969c398baf586a17` gemergt; das Repository ist jetzt im HACS-Default-Katalog. Dieser Nachtrag verändert die historische 1.0.2-Evidenz nicht.

> Englische Fassung: [RELEASE_STATUS_1_0_2.md](RELEASE_STATUS_1_0_2.md). Checkliste vor dem Taggen: [RELEASE_PREFLIGHT.de.md](RELEASE_PREFLIGHT.de.md). Diese Datei ist reine Dokumentation; sie führt keinen Commit, Tag, Release, Login oder Geräteaktion aus.

## Veröffentlichter Stand

- GitHub-Release `v1.0.2` und Tag `v1.0.2` wurden am 2026-12-17 veröffentlicht; `main` und das Manifest nennen `1.0.2`. `quality_scale` bleibt `gold`; die Integration ist rein lesend (`cloud_push`, keine Steuerpfade).
- Veröffentlichte Release-Evidenz (17.12.): Paho-Zertifikatskettenprüfung gegen die eingebettete EMQ-RootCA ist erzwungen, der reine Verschlüsselungs-Fallback entfernt und Dokumentation/Optionsübersetzungen abgeglichen. Der Hostnamenabgleich bleibt nur nach dem separaten Host-Allowlist- und Ketten-Preflight deaktiviert.
- Die datierte 1.0.1-Evidenz (12-Zyklen-HAOS-Soak, Live-TLS-Kette, Gremium 88/100) bleibt als historische Evidenz gültig. Sie ist **kein** frischer 1.0.2-Live-Nachweis.
- CI-Readback 2026-12-20: Hassfest am 19.12. und 20.12. grün; CodeQL, Tests und HACS-Validierung zuletzt am 18.12. grün. In diesem Audit wurde kein Test erneut ausgeführt.
- HACS-Default-Katalog: `#16528` wurde am 2026-12-20 als „stale submission“ geschlossen und durch `#16805` ersetzt; das ist offen. Ein Maintainer-Merge liegt nicht vor. Ein offener PR ist kein Katalogeintrag.

## Lokaler Arbeitsbaum

- Lokaler Branch `docs/public-readme-gold`, HEAD `fc2d1e9`, ist dirty (vier `CONTRIBUTING*.md` geändert, `docs/README.md` untracked). Er ist ein Doku-Branch, **nicht** die Release-Quelle.
- Tag `v1.0.2` zeigt auf `091b9c2` auf `main`, nicht auf den lokalen HEAD. Der lokale MQTT-Client enthält noch einen `tls_verify`-Fallback, den das getaggte Release entfernt hat.
- Von diesem Checkout nicht taggen, veröffentlichen oder behaupten, er sei `v1.0.2`. Erst nach ausdrücklicher Entscheidung über die vorhandenen uncommitteten Doku-Änderungen bewusst mit `main`/`v1.0.2` abgleichen.

## Lücke bis Note 2

| Perspektive | Heute | Für Note 2 nötig | Gate |
|---|---|---|---|
| Integrationstechnik | 2–3 | Tag-/Branch-Drift auflösen, datierte Versionstexte konsistent halten | lokal, danach Commit-Freigabe |
| Live-/HAOS-Reife | 2 | Ein datierter, redigierter Readback der **aktuellen** Version (Entry geladen, Entitäten verfügbar, TLS-Pfad) | Live-/Owner-Freigabe; kein zusätzlicher Login ohne Zustimmung |
| Security-/API-Reife | 3 | Klartext-Passwort-Speicherung härten, Plain-TCP-Defaultwarnung prüfen, Validierung/Fehlerpfade dokumentieren | Code-Änderung nur mit Freigabe |
| Gesamt-Schaubild | 3 | Gremiumseintrag 1.0.2 und Preflight-Checkliste | lokal |
| HACS-Note | 4 | Default-Katalogeintrag über `#16805`, keine doppelten Einreichungen | Maintainer-Entscheidung; PR-Kommentare nur mit Freigabe |

Eine vollständige Risikobeschreibung ohne Code-Härtung ist transparent, hebt aber die Security-Note nicht. Das Klartext-Passwort im Config Entry und der Plain-TCP-Default bleiben der kritische Pfad für Note 2.

## Quellen

- `https://github.com/Ebenhoeh80/zendure_cloud` (Release-Notes, Manifest, Tag, Workflow-Runs; rein lesender Readback 2026-12-20).
- `https://github.com/hacs/default` (PRs #16528 und #16805; rein lesender Readback 2026-12-20).
- Lokal: `README.md`, `CHANGELOG.md`, `docs/1.0_RELEASE_READINESS.md`, `docs/LIVE_SOAK.md`, `docs/HEMS_OFF_LIVE_VERIFICATION.md`.
- `reports/Qualitaetsaudit_HA-Integrationen_2026-12-20.md` und `reports/Qualitaetsanhebung_HA-Integrationen_Note2_HACS_2026-12-20.md`.

Hier werden keine Passwörter, Tokens, Kontonamen, Gerätekennungen oder Schlüssel wiedergegeben.
