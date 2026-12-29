# Checkliste vor dem Taggen (vorbereitet 2026-12-20)

> Englische Fassung: [RELEASE_PREFLIGHT.md](RELEASE_PREFLIGHT.md). Diese Checkliste wurde aus dem Release-Workflow und der Evidenzaufnahme vorbereitet. Sie ist **nicht** als Release-Gate ausgeführt worden; diese Datei erzeugt keinen Tag und kein Release.

## Zweck

`release.yml` wird bei `v*` ausgelöst und ruft den externen Release-Workflow auf, deklariert aber kein `needs: tests`. Die folgende Checkliste muss vor jedem neuen Tag ausgefüllt und datiert werden, damit ein Tag von einem veralteten Branch nicht an CI-Ergebnissen vorbeigeht.

## Gates

- [ ] **Versionenkonsistenz.** `manifest.json`, `hacs.json`, README (alle Sprachen), CHANGELOG (alle Sprachen), Reifeprüfungs-/Roadmap-Status und der Tag-Name nennen dieselbe Version.
- [ ] **Saubere Quelle.** Getaggt wird auf `main`, nicht auf einem dirty Doku-Branch. `git status --short` ist leer oder Änderungen sind ausdrücklich freigegeben und committet. `git describe --tags --exact-match HEAD` passt zum vorgesehenen Tag.
- [ ] **Lokale Gates auf genau diesem Commit.** `ruff check .`, Formatprüfung, `pytest` mit konfigurierter Coverage-Untergrenze (95 % in `pyproject.toml`), `mypy` strict. Zahlen und Datum festhalten.
- [ ] **HA/HACS-Gates.** Hassfest-Manifestprüfung und HACS-Validierung auf demselben Commit grün. Run-URLs und Datum festhalten.
- [ ] **Security-Gates.** CodeQL grün; keine Zugangsdaten, Tokens, Kontonamen, Zertifikatschlüssel oder Gerätekennungen in Diffs, Doku, Diagnostics-Beispielen oder Logs; Redaction-Test in `diagnostics.py` bestanden.
- [ ] **Laufzeit-Gates.** Rein-lesendes Verhalten unverändert: ausschließlich HTTPS-Cloud-Abfragen, keine MQTT-Verbindung und kein Publish-Pfad, keine Laufzeit-Abhängigkeit von Drittanbietern; Passwortbehandlung im Config Entry dokumentiert.
- [ ] **Migrations-Gate.** Regression für die Config-Entry-Migration `0.9 → 1.0` vorhanden und bestanden; Reload nach Optionsänderung hält Entitäten stabil.
- [ ] **Live-Gate.** Ein datierter, redigierter HAOS-Readback der exakten Kandidatenversion liegt vor (Entry geladen, Entitäten verfügbar, Reload-/Ausfallverhalten). Fehlen wird als `unbelegt` vermerkt, nie als grün.
- [ ] **Gremiumseintrag.** Vier Perspektiven (Integrationstechnik, Live-/HAOS-Reife, Security-/API-Reife, Gesamt-Schaubild) mit Evidenzstufen sind dokumentiert. Ein fehlender Eintrag ist keine Freigabe.
- [ ] **Katalogstatus.** Eine kanonische HACS-Default-Einreichung ist benannt; keine Duplikate erzeugen. Der Maintainer-Merge wird als extern vermerkt, nicht als lokale Freigabe.
- [ ] **Rollback-Hinweis.** Vor der Veröffentlichung sind vorheriger Tag und Rollback-Schritte dokumentiert.

## Evidenzvokabular

Nur verwenden: `statisch belegt`, `lokal getestet`, `live verifiziert`, `unbelegt`. Jeder Punkt braucht Datum und Pfad oder Run-URL. Ein leerer Punkt darf blockieren; er darf nie in „grün“ übersetzt werden.

## Freigabegrenze

Das Ausfüllen dieser Checkliste ist lokale Arbeit. Commits, Pushes, Tags, Release-Uploads, PR-/Issue-Kommentare, HACS-Aktionen, Logins und Gerätezugriffe benötigen ausdrückliche Freigabe.
