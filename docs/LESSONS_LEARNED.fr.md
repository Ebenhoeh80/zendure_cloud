# Retours d'expérience

> Français · English primary: [LESSONS_LEARNED.md](LESSONS_LEARNED.md) · Deutsch: [LESSONS_LEARNED.de.md](LESSONS_LEARNED.de.md) · Español: [LESSONS_LEARNED.es.md](LESSONS_LEARNED.es.md)

État au 2027-01-01.

## Enseignements du projet

- Ne pas décrire un ancien transport MQTT comme une architecture actuelle.
- Séparer l'évidence live, mesurée, dérivée, hypothétique, vérifiée et inconnue.
- La découverte HEMS désactivée nécessite une récupération depuis le registre d'appareils HA.
- Isoler les erreurs de détail par appareil et conserver les anciennes valeurs au plus 120 s.
- Vérifier le merge HACS, le catalogue, la version installée et les entités après publication.
- Mettre à jour immédiatement les README/NEXT_STEPS après un événement externe.
- Ne jamais ajouter des secrets, tokens, identifiants d'appareil ou clés privées aux rapports.
- Ne pas renommer les clés d'entité : elles constituent les identifiants uniques.
- Remettre à zéro les totaux d'énergie invalides avec avertissement, sans faux compteur.

## Prédécesseur archivé et route développeur

- Avant `zendure_cloud`, le projet local `Zendure-HAOS` combinait le login compte/mot de passe et un prototype de route développeur MQTT. Il contenait des outils Windows/PowerShell de capture. Ce n'est pas une intégration Home Assistant et il n'est plus maintenu.
- La route développeur n'a pas fourni de données MQTT utiles pour SolarFlow/D0 pendant les périodes de test. Les identifiants développeur, captures brutes et numéros de série ne sont pas conservés dans `zendure_cloud` ni dans cette documentation.
- `zendure_cloud_ro` a été remplacé par `zendure_cloud`. L'intégration actuelle utilise le polling HTTPS signé, des diagnostics rédigés et une découverte en lecture seule HEMS/D0/SolarFlow. Aucun flux MQTT live, identifiant développeur, keyring, publish ou écriture appareil n'est présent dans le dépôt actuel.

## Résultats vérifiés

- PR HACS `#16805` fusionnée le 2027-01-01.
- `v2.1.0` utilise uniquement le polling HTTPS.
- 55/55 entités sont restées disponibles plus de 14 heures lors du readback HEMS désactivé.
- HEMS : 1200 W, 800 W et 63 A.
- Aucun appel d'écriture cloud ni MQTT lors du readback HEMS désactivé.

## Questions ouvertes

- Comparaison indépendante de `outputPower`, `chargePower`, PV, batterie et consommation réseau.
- Acceptation des écritures cloud inconnue ; aucun chemin d'écriture implémenté.
- Pagination des appareils partagés au-delà de 50 systèmes domestiques non mesurée.
- Soak HTTPS de 24 heures encore ouvert.
