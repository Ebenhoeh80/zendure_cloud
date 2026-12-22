# Contribuer

> English primary version: [CONTRIBUTING.md](CONTRIBUTING.md) · Deutsche Fassung: [CONTRIBUTING.de.md](CONTRIBUTING.de.md) · Version française: [CONTRIBUTING.fr.md](CONTRIBUTING.fr.md) · Versión en español: [CONTRIBUTING.es.md](CONTRIBUTING.es.md)

Merci de vouloir améliorer cette intégration Home Assistant. Les contributions sont les bienvenues.

## Avant de commencer

- Pour tout ce qui dépasse une petite correction, **ouvrez d'abord une issue**, afin que nous nous mettions d'accord sur la direction avant que vous ne passiez du temps sur le code.
- Veuillez lire le [README](README.fr.md) et, si vous voulez savoir comment se déroulent les publications, [RELEASING.md](RELEASING.fr.md).

## Déroulement du développement

1. Forkez le dépôt et créez une branche à partir de `main`.
2. Faites une modification ciblée (un seul sujet par pull request).
3. Exécutez les vérifications avant de pousser :

   ```bash
   python -m ruff check custom_components tests tests_ha
   python -m ruff format --check custom_components tests tests_ha
   python -m pytest
   ```

   **Environnement de test sous Windows :** exécutez les tests Home Assistant et pytest dans **WSL2**
   avec un environnement virtuel Python Linux. Les plugins pytest/Home Assistant importent `fcntl`,
   module POSIX de la bibliothèque standard non disponible avec Python natif Windows. Sinon, l'erreur
   est `ModuleNotFoundError: No module named 'fcntl'`.

   ```bash
   cd /mnt/c/Users/<windows-user>/OneDrive/Coding/zendure_cloud
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements-test.txt
   python -m pytest
   ```

   Ne réutilisez pas un `.venv` créé avec Python Windows. WSL et CI doivent suivre les mêmes hypothèses
   Linux ; CI reste l'environnement de référence pour les dépendances POSIX.

4. Ajoutez ou mettez à jour les tests du comportement que vous modifiez, et ajoutez une entrée dans la section de la version non encore publiée, à la fois dans `CHANGELOG.md` et `CHANGELOG.de.md`.
5. Si vous ajoutez ou modifiez un texte visible par l'utilisateur, mettez à jour chaque fichier de traduction du dépôt.
6. Ouvrez une pull request et décrivez **ce qui** a changé, **pourquoi**, et **comment vous l'avez testé** (y compris le compte, l'appareil ou la configuration utilisés, sans données personnelles).

## Niveau de qualité exigé

- Suivez l'[échelle de qualité des intégrations Home Assistant](https://developers.home-assistant.io/docs/core/integration-quality-scale/).
- Ne journalisez jamais de mots de passe ni de tokens. La clé publique intégrée est une donnée publique intentionnelle du protocole ; n'ajoutez pas de clés privées, d'identifiants de compte ou d'identifiants d'appareil. L'entrée de configuration stocke le mot de passe par conception (voir [SECURITY.fr.md](SECURITY.fr.md)) ; n'ajoutez aucun stockage supplémentaire de mots de passe ou de tokens.
- N'ajoutez pas dans `manifest.json` de dépendances que Home Assistant fournit déjà.

## Contributions assistées par IA

L'utilisation d'assistants IA est permise, selon ces règles :

- **Indiquez-le** dans la pull request ou l'issue (par exemple « préparé avec un assistant IA »), afin que les relecteurs sachent qu'ils doivent regarder de près.
- **Vous êtes responsable** de votre contribution. Lisez, comprenez et testez tout ce que vous soumettez ; n'envoyez pas de sortie IA non relue.
- **Testez sur de vrais appareils ou sur le vrai service cloud** lorsque la modification les touche. N'affirmez pas avoir effectué un test que vous n'avez pas exécuté.
- **Aucun secret ni donnée personnelle** dans les prompts, journaux ou exemples (mots de passe, tokens, clés privées, données de compte, numéros de série, identifiants d'appareil). La clé publique intégrée n'est pas un secret.

Le mainteneur travaille également avec des outils d'IA. Chaque modification est relue et testée par un humain avant publication, et les pull requests et issues créées de cette manière portent une mention.

## Publications et versions

Les numéros de version suivent le [Semantic Versioning](https://semver.org/) : une modification incompatible augmente la version majeure, une nouvelle fonctionnalité la version mineure, une correction la version de correctif. Les versions bêta portent un suffixe tel que `0.3.0b3`. Voir [RELEASING.md](RELEASING.fr.md).

## Code de conduite

Soyez bienveillants et respectueux. Voir le [code de conduite](CODE_OF_CONDUCT.fr.md).
