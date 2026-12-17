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

## Jalons 1.0.1 terminés

1. **MQTT TLS et épinglage.** La vérification live RootCA/feuille/émetteur/RSA sur le port 8883 est établie ; le TCP clair sur 1883 reste la valeur par défaut compatible.
2. **HEMS et soak live.** Le soak HAOS de 12 cycles heartbeat/reload est réussi.
3. **Couverture migration et état obsolète.** Le comportement existant app-key, unique IDs, HEMS, découverte et pannes est couvert par des régressions.
4. **Gates CI.** Ruff, typage strict, couverture client de 95 % et HACS/Hassfest sont verts.
5. **Préparation de release.** Le résultat actuel est documenté dans l'[évaluation de préparation 1.0](1.0_RELEASE_READINESS.md).

## Terminé dans 1.0.2

1. **Application du TLS vérifié au transport.** La connexion Paho exige désormais une chaîne de certificats du broker signée par la RootCA EMQ Zendure épinglée ; la vérification du nom d'hôte n'est désactivée qu'après le preflight séparé hôte/chaîne, et le repli chiffrement seul est supprimé.
2. **Alignement de la documentation et du flux de tests.** README, SECURITY, préparation, feuille de route, textes de statut et notes de contribution Windows/WSL ont été synchronisés.

## Prochaines étapes

### Priorité 0 - suivi de release

1. Vérifier 1.0.2 sur une instance HAOS live (HEMS, reconnexion MQTT, TLS vérifié, rollback vers 1.0.1) et consigner le résultat séparément des tests unitaires.
2. Garder [hacs/default#16528](https://github.com/hacs/default/pull/16528) comme seule soumission HACS active ; l'attribution des labels et la revue de l'équipe HACS sont des étapes externes d'approbation.
3. Le doublon [hacs/default#16514](https://github.com/hacs/default/pull/16514) a été fermé comme remplacé le 2026-12-17 ; [hacs/default#16528](https://github.com/hacs/default/pull/16528) reste la soumission active.
4. Vérifier que 1.0.2 est visible dans HAOS Update/Marketplace après le merge du catalogue HACS et garder le corps du PR actif synchronisé.

### Priorité 1 - clore les preuves 1.0

5. Exécuter un soak live reproductible (reload, panne/reconnexion MQTT, 401/reauth, HEMS on/off, valeurs obsolètes, suppression/réajout d'appareils) avec `tools/live_soak.mjs`.
6. Tester les migrations `0.9.x -> 0.10.x -> 0.11.x -> 0.12.x -> 1.0.x` ; conserver les unique IDs et éviter les entités de pack orphelines ou en double.
7. Compléter les comparaisons avec l'application : sens de charge/décharge, PV2/PV4 non nuls, unité de température, `todayEnergy`, `outputPower`/`chargePower` live et entrée réseau dans plusieurs modes.
8. Porter la couverture par module au-delà de 95 % en maintenant la parité WSL/CI.

### Priorité 2 - Gold/Platinum et maturité produit

9. Évaluer une implémentation MQTT asynchrone comme `aiomqtt` ; conserver la compatibilité TCP clair et le TLS vérifié.
10. Revoir les traductions allemande, française et espagnole avec des locuteurs natifs.
11. Clore la parité Authorization-Cloud-Key uniquement après vérification live de l'expiration, de la révocation, du reauth et de l'accès partagé/invité.
12. Garder feuille de route, préparation, changelogs et README public synchronisés après chaque release.

## Hors périmètre

- Écriture sur l'appareil ou modification des réglages. L'intégration reste en lecture seule.
- Contrôle local sur le réseau. Cela relève d'un autre projet.
