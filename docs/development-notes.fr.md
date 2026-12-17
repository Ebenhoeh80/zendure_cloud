# Notes de développement

> English primary version: [development-notes.md](development-notes.md) · Deutsche Fassung: [development-notes.de.md](development-notes.de.md) · Version française: [development-notes.fr.md](development-notes.fr.md) · Versión en español: [development-notes.es.md](development-notes.es.md)

Ces notes s'adressent aux contributeurs et aux mainteneurs. Pour les utilisateurs, voir le [README](../README.fr.md).

## 1. Architecture

Le dépôt comporte deux couches.

**Bibliothèque client** (`custom_components/zendure_cloud/client/`) :

- `crypto.py` : traite la clé publique intégrée de l'application (Base64, SPKI), construit la signature des requêtes et le chiffrement RSA utilisé pour la connexion.
- `api.py` : client HTTP (`ZendureApi`), gestion de session, recherche d'appareils, types d'erreurs `ApiError` et `AuthError`.
- `mapping.py` : transforme les données brutes du cloud en objets `Measurement` avec clé, valeur, unité, statut de preuve et une courte note d'origine.
- `mqtt_feed.py` : analyseur des messages en direct `/report` et énergie, ainsi que l'acheminement des sujets. Couvert par des tests.
- `mqtt_live.py` : flux live via le broker MQTT du cloud (paho-mqtt), TCP clair sur le port 1883 par défaut ; TLS facultatif sur le port 8883 avec preflight RootCA/leaf/émetteur/signatures et vérification de chaîne Paho. Il ne fait que s'abonner et ne publie jamais rien.

Le paquet client n'importe pas Home Assistant. C'est ce qui permet de lancer les tests de la bibliothèque sans Home Assistant (voir section 2).

**Intégration Home Assistant** (`custom_components/zendure_cloud/`) :

- `coordinator.py` : un `DataUpdateCoordinator` qui interroge à l'intervalle réglé (60 secondes par défaut, `DEFAULT_POLL_INTERVAL_S` dans `const.py` ; plage de 10 à 300 secondes, `MIN_POLL_INTERVAL_S` et `MAX_POLL_INTERVAL_S`). Les appels bloquants du client s'exécutent dans l'exécuteur.
  - Une connexion par session. Les types d'appareils non pris en charge sont ignorés.
  - Après la connexion, le coordinateur démarre le flux MQTT si la réponse de connexion contient des données du broker. Les valeurs en direct de plus de 120 secondes (`MQTT_MAX_AGE_S`) ne sont plus utilisées. Un flux défaillant n'arrête pas l'interrogation. Si la requête de détail d'un appareil échoue, celui-ci conserve ses dernières valeurs pendant 120 secondes au maximum (`DETAIL_MAX_AGE_S`) ; ensuite, l'appareil sort du résultat et ses entités affichent « indisponible ».
  - Si le cloud refuse la session (`AuthError`), le coordinateur se reconnecte une fois et relance la requête.
  - Si la seconde tentative est aussi refusée, il lève `ConfigEntryAuthFailed`. Home Assistant lance alors le flux de réauthentification.
  - Les autres erreurs d'API et erreurs réseau lèvent `UpdateFailed`, de sorte que les entités deviennent indisponibles jusqu'à la prochaine interrogation réussie.
  - Une connexion refusée arrête le flux MQTT (`_auth_failed`), car le flux utilise encore le jeton refusé. La réauthentification recharge l'entrée.
  - Les erreurs sont isolées par appareil. Une erreur d'API ou des données inattendues dans la réponse pour un appareil n'arrêtent pas les autres appareils. Les données inattendues sont journalisées une fois par appareil.
  - Appareils partagés (accès invité ou famille) : un échec est journalisé une fois, au niveau information. La partie partagée n'est plus demandée pendant 10 minutes (`SHARED_RETRY_S` dans `client/api.py`). Les appareils partagés de la dernière réussite sont conservés pendant 3600 secondes au maximum (`SHARED_CACHE_MAX_S`).
- `config_flow.py` : demande le compte et le mot de passe, puis vérifie la connexion et la liste des appareils avec la clé intégrée. Il contient aussi l'étape de réauthentification en cas de mot de passe modifié. Pour les entrées de version 1, la copie de clé est supprimée si elle correspond à la clé intégrée ; les anciennes clés personnalisées différentes sont conservées pour compatibilité.
- `sensor.py` : un capteur par clé de mesure. Chaque capteur porte l'attribut `evidence_status`. La plateforme mémorise les ID uniques qu'elle a créés. Une entité retirée du registre des entités est de nouveau créée à la mise à jour suivante, tant que l'appareil fournit sa valeur. `PARALLEL_UPDATES = 0`, car les entités ne font que lire les données du coordinateur.
- `translations/`, `strings.json` : textes de l'interface en anglais, allemand, français et espagnol.

### Statut des preuves

| Statut | Signification |
|---|---|
| `verified` | Comparé à la valeur affichée dans l'application Zendure. |
| `derived` | Découle de la structure de la réponse ou d'une mesure cohérente. Non comparé à l'application. |
| `hypothesis` | Plausible d'après les noms de champs ou les libellés. Non validé. |

Les hypothèses sont créées, mais **désactivées par défaut** (`entity_registry_enabled_default` dans `sensor.py`). Raisons :

- Leur signification (convention de signe, affectation des canaux PV2 et PV4, quel libellé désigne quel flux) n'est pas validée.
- Plusieurs d'entre elles valaient zéro pendant les tests, donc les tests ne montrent pas si elles fonctionnent.
- Des automatisations construites sur une valeur erronée agiraient sur des données incorrectes sans aucune erreur visible.

## 2. Configuration des tests

Deux suites de tests, toutes deux configurées dans `pytest.ini` (`testpaths = tests_ha tests`).

### Tests de la bibliothèque (`tests/`)

```
pip install -r requirements-test.txt
python -m pytest tests
```

`tests/_client.py` charge le paquet client directement depuis son répertoire sous le nom `zendure_client`. Ces tests n'ont pas besoin d'une installation de Home Assistant.

### Tests d'intégration (`tests_ha/`)

Les tests d'intégration utilisent le harnais de test de Home Assistant (`pytest-homeassistant-custom-component`). Ce harnais nécessite Linux, car il utilise `fcntl`. Sous Windows, utilisez WSL ou une machine Linux.

- La dépendance est fixée à `pytest-homeassistant-custom-component>=0.13.375,<0.14`.
- La version 0.13.375 a été utilisée pour les tests. L'affirmation selon laquelle elle prend en charge Home Assistant jusqu'à 2026.10.4 n'est pas vérifiée dans ce dépôt. Les versions plus récentes de Home Assistant peuvent ne pas encore fonctionner avec elle. Si une version plus récente de Home Assistant est installée, vérifiez d'abord la version du harnais.

### Intégration continue

- `.github/workflows/tests.yml` exécute `python -m pytest` sur `ubuntu-latest` avec Python 3.14 uniquement. Cette commande lance les deux suites.
- `.github/workflows/hacs.yml` exécute la validation HACS à chaque push, à chaque pull request et une fois par semaine. Elle est ignorée pour les dépôts privés.

## 3. Limites connues

- **Compteurs journaliers :** la remise à zéro à minuit UTC a été vérifiée en direct les 13 et 14 décembre 2026 pour le soutirage et l'injection réseau. Les deux entités utilisent `TOTAL` avec `last_reset` à `00:00:00 UTC`; les anciennes statistiques négatives à long terme ne sont pas réécrites rétroactivement.
- **Limites des preuves :** PV1 et PV3 sont `verified` sur la base d'un relevé de l'appli pour chacune ; PV2 et PV4 sont `derived` uniquement à 0 W, les comparaisons à des valeurs non nulles restant ouvertes. La puissance PV totale (`solarInputPower`) et la sortie vers la maison (`outputHomePower`) sont chacune `verified` par une comparaison approximativement simultanée avec l'appli ; la sortie vers la maison n'est ni la consommation totale ni la puissance de la batterie seule. Ces observations ne prouvent ni l'égalité entre puissance PV totale et canaux ni le sens du soutirage ou de l'injection réseau.
- **Autres mesures :** la puissance de charge de la batterie est `verified` par rapport à une valeur de l'appli (11 W en charge) ; la puissance de décharge est `derived`, non vérifiée par l'appli. L'entrée CA totale du SolarFlow (`gridInputPower`) est `derived` d'une phase de charge comparée à une prise de mesure, sans comparaison avec l'appli ; les autres modes restent ouverts. La somme de puissance de la batterie et l'énergie du jour restent `hypothesis` ; d'autres champs non vérifiés et les comparaisons d'énergie journalière restent ouverts. L'énergie PV calculée intègre PV1–PV4 et n'a pas été comparée au total solaire journalier de l'appli. Voir [FINDINGS.fr.md](FINDINGS.fr.md), sections 7 et 17.
- **Limite de sortie :** la valeur de la limite de sortie a changé entre les tests. La cause est inconnue.
- **Session unique :** dans nos tests, la connexion avec l'intégration a déconnecté l'application Zendure du téléphone.
- **Points de terminaison non documentés :** Zendure ne documente ni les points de terminaison ni le schéma de signature. Une modification côté serveur peut casser l'intégration sans préavis.

## 4. Enseignements tirés

- Le domaine d'une intégration personnalisée doit être unique parmi toutes les intégrations personnalisées installées. Un conflit provoque des problèmes de configuration difficiles à tracer.
- Les scripts d'aide au déploiement doivent être vérifiés pour le bon domaine avant utilisation.
- La validation HACS ne s'exécute que pour les dépôts publics. Un dépôt privé réussit le workflow sans être validé.
- Garder un seul flux par test de config flow. Vérifier l'état de l'instance de test de Home Assistant avant de relancer un test échoué, afin qu'une nouvelle tentative ne s'appuie pas sur des restes de l'exécution précédente.

## 5. Note méthodologique

La signature des requêtes et le comportement des endpoints ont été déduits de l'application Android Zendure distribuée publiquement, puis vérifiés par rapport aux réponses du cloud. La clé RSA publique du protocole de l'application version 7.2.0 est intégrée à ce dépôt ; c'est une donnée publique du protocole, pas un identifiant de compte. Le dépôt ne contient aucun code de l'application, aucune clé privée, identifiant de compte ni trafic capturé. Une rotation de clé ou modification du protocole côté serveur nécessitera une mise à jour de l'intégration.

Licence : Apache License 2.0 (voir [LICENSE](../LICENSE)).
