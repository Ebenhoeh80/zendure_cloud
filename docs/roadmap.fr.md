# Feuille de route

> English primary version: [roadmap.md](roadmap.md) · Deutsche Fassung: [roadmap.de.md](roadmap.de.md) · Version française: [roadmap.fr.md](roadmap.fr.md) · Versión en español: [roadmap.es.md](roadmap.es.md)

Objectif : l'intégration cloud Zendure en lecture seule la plus fiable pour Home Assistant. Chaque point indique ce qui est terminé et comment cela a été vérifié.

## Terminé dans 0.4.0-beta.1

- **Appareils propres et partagés.** Les appareils qu'un compte voit via son installation (accès invité ou famille) sont trouvés et fusionnés avec les appareils propres grâce à l'identifiant d'appareil. Test du mainteneur sur une instance en fonctionnement (non reproductible depuis le dépôt) : le compte invité et le compte principal reçoivent la même installation et les mêmes identifiants d'appareil.
- **Protection contre les doublons.** Une seconde entrée pour des appareils déjà configurés est refusée avec un message clair. Test du mainteneur avec le compte invité sur une instance en fonctionnement.
- **Réparation en cas de nouvelle connexion nécessaire.** Si le cloud refuse le mot de passe enregistré, une réparation apparaît dans Home Assistant. Avec elle, vous lancez la connexion. Couvert par des tests.
- **Nom complet du compte.** Le titre de l'entrée affiche le nom complet du compte, y compris pour les entrées créées précédemment.
- **Lint et version.** Les contrôles Ruff et le formatage passent ; le workflow de version construit le ZIP à partir de la section du changelog.

## Terminé depuis 0.4.1 (dans 0.5.0)

- **Mises à jour en direct via MQTT (lecture seule).** Le broker MQTT du cloud fournit des valeurs en direct pour le Smart Meter et le SolarFlow entre les interrogations toutes les 60 secondes. L'intégration ne fait que s'abonner et ne publie rien. Vérifié : couvert par des tests unitaires et d'intégration (`tests/test_mqtt_live.py`, `tests_ha/test_mqtt_integration.py`). Ce dépôt ne documente aucune comparaison des valeurs en direct avec l'application.
- **Flux de la batterie nommés selon leur sens.** `outputPackPower` est la puissance de charge : confirmée par rapport à une valeur de l'application (11 W en charge), et des projets externes concordent. `packInputPower` est la puissance de décharge : déduite de projets externes et d'un événement de décharge mesuré, non comparée à l'application. La somme de puissance de la batterie (positive = charge) reste une hypothèse.
- **Entités supprimées de retour sans redémarrage.** Une entité retirée du registre des entités est de nouveau créée à la mise à jour suivante, tant que l'appareil fournit sa valeur. Couvert par `tests_ha/test_sensor_platform.py`.

## Terminé depuis 0.6.0 (dans 0.7.0)

- **Intervalle d'interrogation réglable.** Paramètres > Appareils et services > Zendure Cloud (read-only) > Configurer, champ « Intervalle d'interrogation ». Valeur par défaut : 60 secondes ; plage : 10 à 300 secondes. Mesuré à 10, 30 et 60 secondes : toutes les réponses étaient réussies. La fraîcheur des valeurs n'est pas établie (voir [FINDINGS.fr.md](FINDINGS.fr.md), section 14). Couvert par `tests_ha/test_options.py`.
- **Totaux d'énergie calculés de la batterie.** « Batterie chargée totale » et « Batterie déchargée totale » pour le tableau de bord énergie, intégrés à partir de la puissance de la batterie. Couvert par `tests/test_energy.py` et `tests_ha/test_energy_sensors.py`. Ce sont des estimations, pas encore comparées à l'application.
- **Suppression d'appareils que le cloud ne fournit plus.** Un appareil ne peut être supprimé que si le cloud ne le fournit plus. Couvert par `tests_ha/test_devices.py`.
- **Messages d'erreur traduisibles.** Les erreurs utilisent des clés du bloc exceptions. Couvert par `tests_ha/test_translations.py`, qui vérifie que chaque langue a les mêmes clés.
- **Constats documentés.** Les identifiants d'entités qui ne correspondent pas à leur nom figurent dans le [catalogue des entités](entity-catalog.fr.md). Les codes d'état de la batterie et les mesures d'intervalle figurent dans [FINDINGS.fr.md](FINDINGS.fr.md), sections 13 et 14.

## Terminé depuis 0.7.0 (dans 0.7.1)

- **Vérification de PV1 et PV3 par rapport à l'appli.** Un relevé le 2026-12-11 correspondait à l'appli pour chacune (110 contre 111 W, 125 contre 126 W). Les deux sont activées par défaut. Couvert par `tests/test_mapping.py` et `tests_ha/test_integration.py`. Méthode et limites : [FINDINGS.fr.md](FINDINGS.fr.md), section 17.

## Prochaines priorités

1. Finaliser `v1.0.2` sur la branche TLS/documentation vérifiée, puis lancer les validations complètes.
2. Traiter le PR HACS #16528 et supprimer ou documenter le PR dupliqué #16514.
3. Ajouter les tests de migration, de soak live, de HACS/HAOS et de mesures non encore vérifiées.
4. Évaluer une implémentation MQTT asynchrone pour atteindre les règles Platinum.

## Prochaines priorités

1. Finaliser la branche TLS/documentation vérifiée comme `v1.0.2`, puis exécuter toutes les validations.
2. Gestionner le PR HACS #16528 et supprimer ou documenter le PR dupliqué #16514.
3. Ajouter les tests de migration, de soak live, HACS/HAOS et les preuves de mesures.
4. Évaluer une implémentation MQTT asynchrone pour les règles Platinum.

## Ensuite

1. **Vérification du sens de la batterie.** Le flux de charge a une fois concordé avec l'application (11 W en charge). Une phase naturelle de charge CA a été observée avec une prise de mesure, sans comparaison avec l'appli ; la charge à partir du surplus PV reste non vérifiée. Une décharge sous charge connue n'a pas été comparée à l'application. D'autres comparaisons restent ouvertes.
2. **Vérification des canaux PV.** PV1 et PV3 ne correspondaient à l'appli que sur un relevé. PV2 et PV4 ne correspondaient qu'à 0 W (un relevé). Des mesures en plein jour, à des valeurs non nulles et comparées à l'appli, restent nécessaires pour tous les canaux ; elles diront si les valeurs sont réelles.
3. **Configuration en invité seul.** Le compte invité fonctionne, mais une seconde entrée pour les mêmes appareils est refusée. Supprimer d'abord l'entrée du compte principal permettrait une configuration avec le compte invité seul. Cette décision revient au propriétaire de l'installation.
4. **Unité de la température de la batterie.** Il existe trois lectures (kelvins, formule avec décalage, division simple par 10). Une comparaison avec l'application à une température connue tranchera.
5. **Couverture des tests au-delà de 95 %.** Plusieurs modules sont en dessous de 95 % (coordinateur, cryptographie, flux MQTT).
6. **Règles Platinum.** La dépendance asynchrone (paho-mqtt s'exécute dans son propre thread) et le typage strict ne sont pas encore traités.
7. **Relecture des traductions par des locuteurs natifs.** Les traductions sont automatiques et n'ont pas encore été relues par des locuteurs natifs.
8. **Parité de remplacement par Authorization Cloud Key.** La découverte et MQTT sont vérifiés live, mais la parité HTTP Bearer/détail est rejetée empiriquement (`code=401`). La parité partagé/invité et expiration/révocation reste ouverte. Comparaison détaillée: [LOGIN_METHOD_COMPARISON.md](LOGIN_METHOD_COMPARISON.md) · comparaison entité par entité: [ENTITY_LOGIN_COMPARISON.md](ENTITY_LOGIN_COMPARISON.md).

## Hors périmètre

- Écriture sur l'appareil ou modification des réglages. L'intégration reste en lecture seule.
- Contrôle local sur le réseau. Cela relève d'un autre projet.
