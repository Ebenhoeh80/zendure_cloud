# Veröffentlichung von Zendure Cloud (nur lesend)

> English primary version: [RELEASING.md](RELEASING.md) · Deutsche Fassung: [RELEASING.de.md](RELEASING.de.md) · Version française: [RELEASING.fr.md](RELEASING.fr.md) · Versión en español: [RELEASING.es.md](RELEASING.es.md)

So entsteht eine Veröffentlichung Schritt für Schritt, damit sie nicht vom Gedächtnis einzelner
Personen abhängt. Versionen folgen [Semantic Versioning](https://semver.org/): eine inkompatible
Änderung erhöht die Hauptversion, eine neue Funktion die Nebenversion, eine Korrektur die
Patch-Version. Beta-Versionen tragen ein Suffix wie `0.3.0b3`.

## 1. Vorbereiten

1. Prüfe, dass alles für die Veröffentlichung in `main` zusammengeführt und die CI grün ist.
2. Gib in `CHANGELOG.md`, `CHANGELOG.de.md`, `CHANGELOG.fr.md` und `CHANGELOG.es.md` dem Abschnitt der neuen Version die
   Überschrift `## [x.y.z] - JJJJ-MM-TT` (eckige Klammern und Datum sind Pflicht: der
   Release-Workflow sucht genau diese Überschrift) und stelle darüber einen neuen, leeren
   Abschnitt `## [Unreleased]`. Die vier Sprachabschnitte werden die mehrsprachigen Release-Notizen.
3. Setze die neue Version in `custom_components/zendure_cloud/manifest.json` (`"version"`). Der Tag
   muss genau diesem Wert entsprechen.

## 2. Lokal prüfen

```bash
python -m ruff check custom_components tests tests_ha
python -m ruff format --check custom_components tests tests_ha
python -m pytest
```

Die Tests in `tests_ha/` nutzen das Test-Framework von Home Assistant, das Linux braucht (siehe
README). Die CI führt sie unter Linux mit Python 3.14 aus.

## 3. Pull Request

Öffne einen Pull Request mit Changelog und Versionsänderung, warte auf die CI-Prüfungen (Workflow
`Tests` mit den Jobs `lint` und `test` sowie die HACS-Validierung) und führe das Zusammenführen
in `main` durch.

## 4. Tag setzen

Setze den Tag auf den Merge-Commit von `main` und übertrage ihn:

```bash
git checkout main && git pull
git tag vX.Y.Z
git push origin vX.Y.Z
```

Der Tag **muss** aus `v` und der Version in `manifest.json` bestehen. Stimmen sie nicht überein,
bricht der Release-Workflow ab und veröffentlicht nichts.

## 5. Was der Workflow tut

Der Tag startet `.github/workflows/release.yml`, der den gemeinsamen Workflow `release-zip.yml`
(Version `v1`) aus [`Ebenhoeh80/.github`](https://github.com/Ebenhoeh80/.github) aufruft. Er prüft,
ob der Tag zur Version in `manifest.json` passt, baut `zendure_cloud.zip` (die Dateien der
Integration liegen im Stammverzeichnis des ZIPs, wie HACS es mit `zip_release` erwartet) und legt
das GitHub-Release an oder aktualisiert es, mit dem passenden Abschnitt aus `CHANGELOG.md` und dem
ZIP als Anhang. Ein zweiter Job liest den Abschnitt derselben Version aus `CHANGELOG.de.md` und
hängt die Fassungen aus DE, FR und ES in `<details>`-Blöcken an, damit die Notizen mehrsprachig sind.

**Pre-Release:** Der gemeinsame Workflow markiert ein Release nur dann als Pre-Release, wenn der Tag
einen Bindestrich enthält (etwa `v0.3.0-rc.1`). Beta-Tags wie `v0.3.0b3` enthalten keinen. Prüfe
deshalb nach jedem Lauf, ob das Release als Pre-Release markiert ist. Falls nicht, setze es mit
`gh release edit vX.Y.Z --prerelease`.

## 6. Release prüfen

- Die Release-Seite zeigt den englischen Changelog-Text, deutsche, französische und spanische Abschnitte in `<details>`-Blöcken und den Anhang
  `zendure_cloud.zip`.
- HACS bietet die neue Version an. Wenn das langsam geht, aktualisiere in HACS die Informationen
  des Repositorys (*Update information*).

## 7. Live-System aktualisieren und prüfen

Mache zuerst ein Backup von Home Assistant. Aktualisiere dann über HACS und starte Home Assistant
neu. Prüfe, dass die Entitäten verfügbar sind und der Diagnose-Download die neue Version zeigt.
In unseren Tests meldete die Anmeldung die Zendure-App ab; melde dich dort danach wieder an (siehe README).

## 8. Nach der Veröffentlichung

- **Prüfe die README bei jedem Release** (`README.md`, `README.de.md`, `README.fr.md` und `README.es.md`) und passe sie bei Bedarf an:
  - Sie beschreibt das Release: Funktionen, Grenzen, unterstützte Geräte, Versionsangaben und
    Einrichtungsschritte.
  - Englisch ist die Primärfassung. Deutsch, Französisch und Spanisch sind vollständig und gleichwertig: gleiche Abschnitte,
    gleiche Nummerierung der `##`-Überschriften, gleiche Warnungen.
  - Keine internen IDs, persönlichen Pfade, Kontonamen oder Geheimnisse. Nicht bestätigte Werte sind
    als unbestätigt gekennzeichnet.
  - Jeder Link funktioniert. Jede Aussage zu Zeiten oder Grenzen lässt sich auf Code oder Test
    zurückführen.
- Prüfe danach `info.md`, die Übersetzungen und `docs/` gegen das Release.
