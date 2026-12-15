# Publication de Zendure Cloud (lecture seule)

> English primary version: [RELEASING.md](RELEASING.md) · Deutsche Fassung: [RELEASING.de.md](RELEASING.de.md) · Version française: [RELEASING.fr.md](RELEASING.fr.md) · Versión en español: [RELEASING.es.md](RELEASING.es.md)

Voici comment réaliser une version, étape par étape, afin que la procédure ne dépende pas de la mémoire de quelqu'un. Les versions suivent le [Semantic Versioning](https://semver.org/) : un changement incompatible augmente la version majeure, une nouvelle fonction la version mineure, une correction la version de correctif (patch). Les versions bêta portent un suffixe tel que `0.3.0b3`.

## 1. Préparer

1. Vérifiez que tout ce qui est prévu pour la version est fusionné dans `main` et que la CI est verte.
2. Dans `CHANGELOG.md`, `CHANGELOG.de.md`, `CHANGELOG.fr.md` et `CHANGELOG.es.md`, donnez à la section de la nouvelle version le titre `## [x.y.z] - YYYY-MM-DD` (les crochets et la date sont obligatoires : le workflow de publication recherche exactement ce titre), puis placez au-dessus une nouvelle section vide `## [Unreleased]`. Les quatre sections linguistiques deviendront les notes de version multilingues.
3. Indiquez la nouvelle version dans `custom_components/zendure_cloud/manifest.json` (`"version"`). Le tag doit correspondre exactement à cette valeur.

## 2. Vérifier en local

```bash
python -m ruff check custom_components tests tests_ha
python -m ruff format --check custom_components tests tests_ha
python -m pytest
```

Les tests de `tests_ha/` utilisent le framework de test de Home Assistant, qui nécessite Linux (voir le README). La CI les exécute sous Linux avec Python 3.14.

## 3. Pull request

Ouvrez une pull request contenant le changelog et le changement de version, attendez les contrôles de la CI (workflow `Tests` avec les jobs `lint` et `test`, ainsi que la validation HACS) puis fusionnez-la dans `main`.

## 4. Poser le tag

Posez le tag sur le commit de fusion de `main` et envoyez-le :

```bash
git checkout main && git pull
git tag vX.Y.Z
git push origin vX.Y.Z
```

Le tag **doit** être `v` suivi de la version indiquée dans `manifest.json`. Si les deux ne correspondent pas, le workflow de publication échoue et rien n'est publié.

## 5. Ce que fait le workflow

Le tag lance `.github/workflows/release.yml`, qui appelle le workflow partagé `release-zip.yml` (version `v1`) de [`Ebenhoeh80/.github`](https://github.com/Ebenhoeh80/.github). Il vérifie que le tag correspond à la version du manifest, construit `zendure_cloud.zip` (les fichiers de l'intégration se trouvent à la racine du ZIP, comme HACS l'attend avec `zip_release`), puis crée ou met à jour la version GitHub (release) avec la section correspondante de `CHANGELOG.md` et le ZIP en pièce jointe. Un second job lit les sections de la même version dans `CHANGELOG.de.md`, `CHANGELOG.fr.md` et `CHANGELOG.es.md` et les ajoute dans des blocs `<details>`, afin que les notes de version soient multilingues.

**Préversion :** le workflow partagé ne marque une version comme préversion que si le tag contient un tiret (par exemple `v0.3.0-rc.1`). Les tags bêta comme `v0.3.0b3` n'en contiennent pas. Vérifiez donc après chaque exécution que la version est marquée comme préversion. Si ce n'est pas le cas, définissez-le avec `gh release edit vX.Y.Z --prerelease`.

## 6. Vérifier la version

- La page de la version affiche le texte anglais du changelog, les sections allemande, française et espagnole dans des blocs `<details>` ainsi que la pièce jointe `zendure_cloud.zip`.
- HACS propose la nouvelle version. Si cela prend du temps, utilisez *Update information* sur le dépôt dans HACS.

## 7. Mettre à jour et vérifier un système en service

Faites d'abord une sauvegarde de Home Assistant. Mettez ensuite à jour via HACS, puis redémarrez Home Assistant. Vérifiez que les entités sont disponibles et que le téléchargement des diagnostics affiche la nouvelle version. Lors de nos tests, la connexion a déconnecté l'application Zendure ; reconnectez-vous ensuite dans cette application (voir le README).

## 8. Après la publication

- **Vérifiez le README à chaque version** (`README.md`, `README.de.md`, `README.fr.md` et `README.es.md`) et adaptez-le si nécessaire :
  - Il décrit la version : fonctions, limites, appareils pris en charge, indications de version et étapes de configuration.
  - L'anglais est la version principale. L'allemand, le français et l'espagnol sont complets et équivalents : mêmes sections, même numérotation des titres `##`, mêmes avertissements.
  - Aucun identifiant interne, chemin personnel, nom de compte ni secret. Les valeurs non vérifiées sont signalées comme telles.
  - Chaque lien fonctionne. Chaque affirmation sur les délais ou les limites peut être rattachée au code ou à un test.
- Vérifiez ensuite `info.md`, les traductions et `docs/` par rapport à la version.
