# Mitwirken

> English primary version: [CONTRIBUTING.md](CONTRIBUTING.md) · Deutsche Fassung: [CONTRIBUTING.de.md](CONTRIBUTING.de.md) · Version française: [CONTRIBUTING.fr.md](CONTRIBUTING.fr.md) · Versión en español: [CONTRIBUTING.es.md](CONTRIBUTING.es.md)

Danke, dass du diese Home-Assistant-Integration verbessern möchtest. Beiträge sind willkommen.

## Bevor du anfängst

- Bei allem, was größer als eine kleine Korrektur ist, **zuerst ein Issue eröffnen**, damit wir
  die Richtung abstimmen, bevor du Zeit in Code investierst.
- Lies bitte die [README](README.de.md) und, wenn dich interessiert, wie Veröffentlichungen
  ablaufen, [RELEASING.de.md](RELEASING.de.md).

## Ablauf der Entwicklung

1. Forke das Repository und lege einen Branch von `main` an.
2. Mache eine fokussierte Änderung (ein Thema pro Pull Request).
3. Führe die Prüfungen vor dem Push aus:

   ```bash
   python -m ruff check custom_components tests tests_ha
   python -m ruff format --check custom_components tests tests_ha
   python -m pytest
   ```

   **Windows-Testumgebung:** Führe die Home-Assistant- und pytest-Prüfung in **WSL2** mit einer
   Linux-Python-Umgebung aus. Die pytest-/Home-Assistant-Plugins importieren `fcntl`, ein
   POSIX-only-Modul der Python-Standardbibliothek, das unter nativem Windows-Python nicht verfügbar ist.
   Dadurch entsteht sonst `ModuleNotFoundError: No module named 'fcntl'`.

   ```bash
   cd /mnt/c/Users/<windows-user>/OneDrive/Coding/zendure_cloud
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements-test.txt
   python -m pytest
   ```

   Verwende keine virtuelle Umgebung, die mit Windows-Python erstellt wurde. WSL und CI müssen dieselben
   Linux-Laufzeitannahmen verwenden; CI ist die Referenzumgebung für POSIX-Abhängigkeiten.

4. Füge Tests hinzu oder passe sie an das geänderte Verhalten an und ergänze einen Eintrag im
   Abschnitt der noch nicht veröffentlichten Version in `CHANGELOG.md` und `CHANGELOG.de.md`.
5. Wenn du sichtbaren Text hinzufügst oder änderst, aktualisiere jede Übersetzungsdatei im
   Repository.
6. Öffne einen Pull Request und beschreibe **was** sich geändert hat, **warum** und **wie du es
   getestet hast** (mit welchem Konto, Gerät oder Setup, ohne persönliche Daten).

## Qualitätsanspruch

- Orientiere dich an der [Qualitätsskala für Home-Assistant-Integrationen](https://developers.home-assistant.io/docs/core/integration-quality-scale/).
- Protokolliere niemals Passwörter oder Tokens. Der eingebettete App-Public-Key ist bewusst ein öffentlicher Protokollwert; füge keine privaten Schlüssel, Kontozugangsdaten oder Geräte-Kennungen hinzu. Der Konfigurationseintrag speichert das Passwort bewusst (siehe [SECURITY.de.md](SECURITY.de.md)); füge keine weitere Speicherung von Passwörtern oder Tokens hinzu.
- Keine Abhängigkeiten in `manifest.json`, die Home Assistant ohnehin mitbringt.

## KI-gestützte Beiträge

KI-Assistenten dürfen verwendet werden, mit diesen Regeln:

- **Sag es** im Pull Request oder Issue (z. B. „mit einem KI-Assistenten vorbereitet“), damit
  Reviewer genauer hinsehen.
- **Du bist verantwortlich** für den Beitrag. Lies, verstehe und teste alles, was du einreichst;
  reiche keine ungeprüfte KI-Ausgabe ein.
- **Teste mit echten Geräten oder der echten Cloud**, wenn die Änderung sie berührt. Behaupte
  keinen Test, den du nicht ausgeführt hast.
- **Keine Geheimnisse oder personenbezogenen Daten** in Prompts, Logs oder Beispielen (Passwörter, Tokens, private Schlüssel, Kontodaten, Seriennummern, Geräte-Kennungen). Der eingebettete öffentliche App-Schlüssel ist kein Geheimnis.

Der Maintainer arbeitet ebenfalls mit KI-Werkzeugen. Jede Änderung wird vor der Veröffentlichung
von einem Menschen geprüft und getestet; Pull Requests und Issues, die so entstehen, enthalten
einen Hinweis.

## Releases und Versionen

Versionsnummern folgen [Semantic Versioning](https://semver.org/): eine inkompatible Änderung
erhöht die Hauptversion, eine neue Funktion die Nebenversion, eine Korrektur die Patch-Version.
Beta-Versionen tragen ein Suffix wie `0.3.0b3`. Siehe [RELEASING.de.md](RELEASING.de.md).

## Verhaltenskodex

Sei freundlich und respektvoll. Siehe den [Verhaltenskodex](CODE_OF_CONDUCT.de.md).
