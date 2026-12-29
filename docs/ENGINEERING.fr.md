# Notes d'ingénierie : architecture, flux de données, modes de défaillance, contrôles qualité

> **Preuve historique :** Cette page documente l'état à sa date d'origine. Le flux MQTT en direct, le capteur binaire HEMS et les entités uniquement en direct `sf_output_power_w`/`sf_charge_power_w` ont été supprimés le 2026-12-29 ; l'intégration utilise désormais uniquement l'interrogation HTTPS du cloud.

> English primary version: [ENGINEERING.md](ENGINEERING.md) · Deutsche Fassung: [ENGINEERING.de.md](ENGINEERING.de.md) · Version française: [ENGINEERING.fr.md](ENGINEERING.fr.md) · Versión en español: [ENGINEERING.es.md](ENGINEERING.es.md)

Interface cloud : [API.fr.md](API.fr.md).

Cette page décrit le fonctionnement de l'intégration : ses composants et son flux de données, ses constantes de temporisation, ses threads, ce qui peut échouer et comment elle se rétablit, comment les données sont classées, quels contrôles sont exécutés et quelles options ont été écartées. Le comportement provient du code source dans le code source de la version 0.5.1 (dernière mise à jour le 2026-12-10). Les mesures portent une date. Tout ce qui n'a pas de source dans le code ou dans une mesure datée est marqué *non vérifié*.

## 1. Architecture et flux de données

### Composants

| Composant | Fichier | Rôle |
|---|---|---|
| Client HTTP | `client/api.py` | Requêtes signées, en lecture seule, vers le cloud (connexion, listes d'appareils, détails). Utilise la session aiohttp que Home Assistant partage. |
| Clé et signature | `client/crypto.py`, `const.py` | Traite la clé RSA publique intégrée du protocole de l'application Android Zendure et construit l'en-tête de signature de chaque requête. C'est une donnée publique du protocole, pas un identifiant. |
| Flux en direct | `client/mqtt_live.py`, `client/mqtt_feed.py` | S'abonne au broker MQTT du cloud avec paho-mqtt, dans son propre thread. Analyse les messages. Ne publie jamais. |
| Correspondance | `client/mapping.py` | Transforme les données brutes en objets `Measurement` avec clé, unité et statut de preuve. |
| Coordinateur | `coordinator.py` | Interroge à l'intervalle réglé (60 s par défaut), gère la session, démarre et arrête le flux en direct, conserve les valeurs, déclenche la réparation et le flux de réauthentification. |
| Entités | `sensor.py`, `entity.py` | Une entité par appareil et clé de mesure. Disponibilité et identifiants uniques. |
| Flux de configuration | `config_flow.py` | Configuration, réauthentification et reconfiguration. Vérifie la clé, la connexion et la liste d'appareils avant l'enregistrement. |
| Réparations | `repairs.py` | Problème réparable `reauth_required` lorsque le mot de passe enregistré a été refusé. |
| Diagnostic | `diagnostics.py` | Téléchargement avec les valeurs de mesure et leur statut. Les données d'accès et les identifiants sont masqués. |
| Configuration de l'entrée | `__init__.py` | Crée le coordinateur, lance la première actualisation et configure la plateforme capteur. |

Le paquet `client/` n'importe pas Home Assistant ; ses tests fonctionnent donc sans lui (section 6).

### Flux de données

```
 Home Assistant (event loop)                                  Zendure cloud (outside)
 ---------------------------                                  -----------------------
 config flow ---------> ZendureApi ---- HTTPS POST ---------> sign-in, device lists, details
                           ^
 coordinator (every 60 s)--+   one sign-in per session
     |  device list -> shared path (unless paused) -> detail per supported device
     |  mapping -> held values (max. 120 s) -> fresh live values overlay (max. 120 s)
     v
 coordinator.data --------> sensor entities (one per device and key)
     ^
     | call_soon_threadsafe
 paho network thread <----- ZendureMqttFeed <--- TCP port 1883 (subscribe only) ---> broker
 coordinator, sign-in rejected ----> repair issue + reauthentication flow
 diagnostics download <----- coordinator.data + entry data (redacted)
```

Une interrogation, étape par étape :

1. S'il n'y a pas de session, se connecter. La réponse de connexion contient aussi les données du broker.
2. Lire la liste d'appareils du consommateur. Si elle échoue, l'interrogation échoue.
3. Sauf si le chemin partagé est suspendu, lire les systèmes domestiques et leurs listes d'appareils. Fusionner par identifiant d'appareil, les appareils propres en premier.
4. Démarrer ou redémarrer le flux en direct si sa signature a changé (section 3).
5. Demander les détails de chaque appareil pris en charge (smart meter ou SolarFlow), analyser la réponse et, en cas d'erreur, conserver brièvement les dernières valeurs (section 4).
6. Superposer les valeurs MQTT en direct vieilles de 120 s au plus, enregistrer le résultat et mettre à jour les entités.

Requêtes par interrogation (déduites du code, non mesurées) : normalement 2 + S + D, où S est le nombre de systèmes domestiques de la première page et D le nombre d'appareils pris en charge. Pendant la pause de 600 s qui suit un échec du chemin partagé : 1 + D.

## 2. Constantes de temporisation

Toutes les valeurs sont lues dans le code.

| Constante | Valeur | Emplacement | Rôle |
|---|---|---|---|
| `DEFAULT_POLL_INTERVAL_S`, `MIN_POLL_INTERVAL_S`, `MAX_POLL_INTERVAL_S` | 60 s par défaut, 10 s à 300 s | `const.py` | Valeur par défaut et plage de l'intervalle d'interrogation du cloud, réglable sous Configurer. |
| `REQUEST_TIMEOUT_S` | 30 s | `client/api.py` | Délai total de chaque requête HTTP. |
| `VALIDATE_TIMEOUT_S` | 65 s | `const.py` | Durée totale de la connexion et de la liste d'appareils dans le flux de configuration. |
| `SHARED_RETRY_S` | 600 s | `client/api.py` | Pause avant une nouvelle requête du chemin partagé après un échec. |
| `SHARED_CACHE_MAX_S` | 3600 s | `client/api.py` | Âge maximal de la dernière liste d'appareils partagés réussie, encore utilisée pendant les échecs. |
| `DETAIL_MAX_AGE_S` | 120 s | `coordinator.py` | Durée maximale de conservation des dernières valeurs d'un appareil après une requête de détail échouée. |
| `MQTT_MAX_AGE_S` | 120 s | `coordinator.py` | Âge maximal d'une valeur MQTT en direct encore affichée. |
| `KEEPALIVE_S` | 30 s | `client/mqtt_live.py` | Intervalle keepalive MQTT. |
| `RECONNECT_MIN_S` | 1 s | `client/mqtt_live.py` | Délai minimal avant une tentative de reconnexion MQTT. |
| `RECONNECT_MAX_S` | 300 s | `client/mqtt_live.py` | Délai maximal entre deux tentatives de reconnexion MQTT. |

Autres valeurs fixes : `MQTT_PORT` vaut 1883 (`client/mqtt_live.py`). `NO_ESTIMATE_MINUTES` vaut 59940 (999 h) dans `client/mapping.py` ; une valeur de temps restant égale ou supérieure est affichée comme indisponible.

## 3. Concurrence et cycle de vie

- **Une seule boucle d'événements.** Le flux de configuration, le coordinateur, les entités et le diagnostic s'exécutent dans la boucle d'événements de Home Assistant. Le client HTTP est asynchrone (aiohttp). L'état du coordinateur (valeurs, horodatages des détails, handle du flux) n'est écrit que dans la boucle d'événements. Le seul travail exécuté dans l'executor est `feed.stop`, car la déconnexion du client paho bloque.
- **Thread MQTT.** `client.loop_start()` démarre la boucle réseau paho dans son propre thread. Les callbacks de connexion et de message s'y exécutent. Les abonnements sont créés dans le callback de connexion et sont donc renouvelés après chaque reconnexion.
- **Transmission à la boucle.** Un message analysé est transmis avec `hass.loop.call_soon_threadsafe` à `_async_apply_live`, un callback de la boucle. Il enregistre la valeur avec un horodatage, reconstruit les données du coordinateur et notifie les entités. Il n'appelle **pas** `async_set_updated_data`, car cela redémarrerait le minuteur d'interrogation de 60 s à chaque message. Le gestionnaire de messages intercepte ses propres exceptions dans le thread MQTT, car une exception non gérée mettrait fin au thread réseau paho et, avec lui, au flux en direct.
- **Signature du flux.** Le flux n'est redémarré que si sa signature change : (génération de connexion, identifiants triés des appareils pris en charge). La génération de connexion augmente à chaque connexion ; une nouvelle connexion obtient donc un flux avec les nouvelles données de connexion au broker. Un flux inchangé est conservé d'une interrogation à l'autre.
- **Moments d'arrêt.** Le flux est arrêté (a) lors du déchargement de l'entrée de configuration (enregistré avec `async_on_unload`), (b) lorsque la signature change et (c) lorsqu'une connexion est refusée. Dans le cas (c), `_auth_failed` planifie l'arrêt sous forme de tâche, car le flux utilise encore le jeton rejeté. La réauthentification recharge ensuite l'entrée.
- **Échec du démarrage.** Si le flux ne peut pas démarrer, un avertissement est journalisé et l'interrogation du cloud continue. La signature n'est pas enregistrée ; la prochaine interrogation réessaie donc.
- **Ordre.** L'arrêt vide d'abord les valeurs en direct, puis déconnecte. Un message que le thread MQTT a transmis avant l'arrêt peut encore être appliqué ensuite (section 8).

## 4. Modes de défaillance et reprise

| Défaillance | Effet | Reprise |
|---|---|---|
| Erreur réseau ou délai dépassé sur une requête de l'interrogation | L'interrogation échoue (`UpdateFailed`). Toutes les entités de l'entrée deviennent indisponibles. | La prochaine interrogation, après l'intervalle d'interrogation. Il n'y a pas de nouvel essai dans la même interrogation. |
| Erreur HTTP ou code de réponse inattendu | Comme ci-dessus. Le journal ne contient que le code. | La prochaine interrogation. |
| Session refusée pendant une interrogation (HTTP 401 ou code 401) | Une nouvelle connexion et une nouvelle tentative de l'interrogation. | Automatique. Si la nouvelle tentative est aussi refusée, la ligne de réauthentification s'applique. |
| Mot de passe enregistré refusé (lors de la connexion ou après la nouvelle tentative) | `ConfigEntryAuthFailed`. Problème de réparation `reauth_required`. Flux en direct arrêté. L'interrogation s'arrête. | L'utilisateur confirme la réparation et saisit le mot de passe. La réauthentification recharge l'entrée. |
| Réponse de connexion sans jeton d'accès | Erreur avec le code 200. L'interrogation échoue. | La prochaine interrogation se reconnecte. |
| Le chemin partagé échoue (systèmes domestiques ou leurs listes d'appareils) | Seuls les appareils propres sont interrogés. Une entrée d'information dans le journal. | Le chemin partagé est suspendu 600 s. Jusqu'à l'expiration du cache (3600 s), la dernière liste d'appareils partagés est utilisée. La reprise est journalisée une seule fois. |
| Requête de détail échouée pour un appareil | Ses dernières valeurs sont conservées 120 s au plus. Les autres appareils se mettent à jour normalement. | La prochaine requête de détail réussie. Après 120 s, les entités de l'appareil sont indisponibles. |
| Structure inattendue dans la réponse d'un appareil | Comme ci-dessus. Un avertissement par appareil, qui ne nomme que le type d'exception. | La prochaine réponse réussie de cet appareil. |
| Éléments inattendus dans la liste d'appareils du consommateur | Les éléments sans les clés attendues sont ignorés sans message. | La prochaine interrogation. |
| L'interrogation du cloud échoue alors que des valeurs MQTT en direct continuent d'arriver | Les valeurs en direct sont enregistrées, mais les entités restent indisponibles parce que la dernière interrogation a échoué. | La prochaine interrogation réussie. |
| Le broker MQTT refuse la connexion ou est injoignable | L'interrogation continue. Les refus ne sont journalisés qu'au niveau debug. | paho réessaie avec un délai compris entre 1 s et 300 s. |
| Le flux MQTT ne peut pas démarrer | Un avertissement par interrogation. L'interrogation continue. | La prochaine interrogation réessaie. |
| Le message MQTT n'est pas du JSON ou pas un objet JSON | Message ignoré (journal debug). | Aucune action nécessaire. |
| Valeur en direct de plus de 120 s | Non affichée. La valeur du cloud est utilisée si elle existe. Les entités SolarFlow qui ne reposent que sur le direct deviennent indisponibles. | Le prochain message en direct. |
| Réponse de connexion sans données de broker exploitables, ou mot de passe du broker impossible à déchiffrer | Pas de flux. Interrogation du cloud uniquement. | Les données du broker sont relues à la prochaine connexion. |
| L'URL régionale de la réponse de connexion n'est pas en HTTPS | L'URL de base par défaut est utilisée. | Aucune action nécessaire. |
| Le flux de configuration dure plus de 65 s | Erreur `cannot_connect`. | L'utilisateur soumet à nouveau le formulaire. |
| La clé d'application enregistrée ne peut pas être lue | Erreur de configuration (`ConfigEntryError`). | Reconfigurer avec une clé valide. |

Si la liste des appareils ne peut pas être lue, les appareils deviennent indisponibles immédiatement (comportement par défaut de Home Assistant). La durée de conservation de 120 s ne s'applique qu'à une requête de détail échouée d'un seul appareil.

## 5. Sémantique des données et modèle de statut

Chaque mesure a l'un des trois statuts de preuve. Le statut est défini champ par champ dans `client/mapping.py`.

| Statut | Signification | Entité créée activée |
|---|---|---|
| `verified` | Comparé à une valeur affichée dans l'application Zendure. | oui |
| `derived` | Découle de la structure des données ou d'une mesure cohérente. Non comparé à l'application. | oui |
| `hypothesis` | Plausible d'après le nom ou l'étiquette d'un champ. Non validé. | non |

Règles :

- Le statut est exposé comme attribut d'entité `evidence_status`.
- Les entités d'hypothèse sont créées désactivées (`entity_registry_enabled_default`, `sensor.py`). Leur nom affiché porte la marque « (non vérifié) » (anglais : « (unverified) » ; allemand : « (unbestätigt) » ; espagnol : « (no verificado) »). La somme de la puissance de la batterie fait exception : son nom indique la convention de signe (« positive = charging ») et ne porte aucune marque.
- Les entités conservent leur clé et leur identifiant unique (`<deviceId>_<key>`) lorsqu'un nom affiché change.
- Une mesure dont la valeur est `None` rend l'entité disponible avec l'état « inconnu ». Une mesure absente rend l'entité indisponible.
- Sens de la batterie : le flux A (`outputPackPower`) est la puissance de charge, vérifiée par rapport à une valeur de l'application. Le flux B (`packInputPower`) est la puissance de décharge, dérivée. Leur différence est une hypothèse. Détails : [entity-catalog.md](entity-catalog.fr.md).
- Le statut de chaque champ, avec sa justification, figure dans [entity-catalog.md](entity-catalog.fr.md). Les preuves à l'origine de chaque statut figurent dans [FINDINGS.md](FINDINGS.fr.md).

### Mesures

| Date | Mesure | Résultat |
|---|---|---|
| 2026-12-10 | SolarFlow : série MQTT de 600 s (69 messages) et 11 échantillons Home Assistant à intervalles de 60 s | Un événement de sortie d'environ 25 s à environ 800 W. Tous les autres champs constants ou nuls. Aucune charge et aucun ensoleillement observés. |
| 2026-12-10 | Smart meter : puissance intégrée sur 603 s, comparée au compteur d'énergie | 2255 Wh intégrés, hausse du compteur de 2141 Wh : écart d'environ -5 %. |
| 2026-12-10 | Exécution locale de la suite de tests du dépôt | 131 tests réussis. Vérification et contrôle de format Ruff sans erreur. |
| non enregistré | Charge, comparée à l'application | 11 W, statut vérifié. Source : [entity-catalog.md](entity-catalog.fr.md). |
| non enregistré | Événement de décharge | Environ 799 W avec une chute de tension. Le flux B correspondait ; l'état de charge a augmenté dans la même minute. |
| non enregistré | Compteur d'énergie journalier pendant une décharge de 10 minutes | 0,57 Wh, différent du bilan journalier de l'application. Statut hypothèse. |

## 6. Contrôles qualité

### Intégration continue

| Tâche | Workflow | Vérifications |
|---|---|---|
| lint | `tests.yml` | `ruff check` et `ruff format --check` sur `custom_components`, `tests` et `tests_ha`. Python 3.14. |
| test | `tests.yml` | `pytest`, qui exécute les deux suites. Python 3.14 sous Ubuntu. |
| Validation HACS | `hacs.yml` | Action HACS (catégorie integration) à chaque push, à chaque pull request et chaque semaine. Ignorée pour les dépôts privés. |
| release | `release.yml` | Publication ZIP pour les étiquettes de version `v*`. Les notes de version allemandes sont ajoutées depuis `CHANGELOG.de.md`. |

Les workflows ne contiennent ni étape mypy ni seuil de couverture.

### Types de tests

- **Tests de bibliothèque (`tests/`)** chargent `client/` directement, sans Home Assistant. Les sockets réseau sont désactivés avec `pytest-socket`. Le module de test de l'API ne réactive l'adresse de bouclage que pour un serveur de test local.
- **Tests d'intégration (`tests_ha/`)** utilisent le harnais de test de Home Assistant `pytest-homeassistant-custom-component` (plage de versions `>=0.13.375,<0.14`, fichier `requirements-test.txt`). Selon [development-notes.md](development-notes.fr.md), le harnais nécessite Linux ou WSL, car il utilise `fcntl`.

### Exigences minimales pour une modification

- Le lint et les tests réussissent dans la CI.
- La documentation et le CHANGELOG sont mis à jour dans chaque version linguistique que possède le dépôt.
- Aucune donnée de compte, aucun identifiant d'appareil, aucun numéro de série, aucun jeton ni aucune clé d'application dans le code, la documentation, les tests ou les journaux (modèle de pull request).

## 7. Options écartées

- **Un second chemin de données hors du cloud Zendure.** Écartée. L'intégration ne lit que le cloud Zendure (HTTP et MQTT du cloud). Les autres chemins ne sont pas implémentés, et la feuille de route place la commande des appareils hors de cette intégration.
- **Interrogation uniquement par MQTT.** Écartée. Le flux en direct couvre trois valeurs du smart meter et deux champs SolarFlow (`map_mqtt_report`, `map_mqtt_energy`). Toutes les autres entités ont besoin du détail HTTP. Les messages en direct présentent aussi des lacunes ; l'interrogation est donc la source complète.
- **`async_set_updated_data` pour chaque message MQTT.** Écartée. Cela redémarre le minuteur d'interrogation de 60 s à chaque message ; des messages fréquents retarderaient donc l'interrogation du cloud.
- **Connexion à chaque interrogation.** Écartée. Une seule session par compte est observée (voir [API.fr.md](API.fr.md), section 7). Chaque connexion remplacerait la session, et l'application serait déconnectée à chaque interrogation.
- **Conserver d'anciennes valeurs sans limite d'âge.** Écartée. Des valeurs périmées paraîtraient actuelles, et les automatisations agiraient sur elles. Limites : 120 s pour les valeurs de détail, 120 s pour les valeurs en direct.
- **Garder les valeurs invité comme actuelles pendant la panne du chemin partagé.** Écartée. Les appareils invité restent dans la liste d'appareils, donc leurs détails continuent d'être demandés. Leurs valeurs sont conservées 120 s au plus après une requête de détail échouée, puis elles deviennent indisponibles.
- **Réessayer le chemin partagé à chaque interrogation après un échec.** Écartée. La partie partagée est facultative. Le code la suspend 600 s ; un chemin partagé en échec n'ajoute donc aucune requête chaque minute.
- **Permuter les champs de flux de la batterie sans mesure.** Écartée. Un événement de décharge se contredit sur les valeurs de flux, et une permutation modifierait les valeurs et les automatisations sans mesure à l'appui.
- **Renommer les clés d'entité.** Écartée. Les clés forment les identifiants uniques (`<deviceId>_<key>`). Un renommage crée de nouvelles entités et laisse les anciennes orphelines, avec leur historique. Les noms affichés peuvent changer ; les clés non.

## 8. Limites connues et points ouverts

- **Sens de la batterie.** La charge à partir de l'excédent PV ou du réseau, et la décharge sous une charge connue, ne sont pas comparées à l'application. Voir les points ouverts dans [entity-catalog.md](entity-catalog.fr.md).
- **Canaux PV.** Toutes les valeurs PV étaient nulles dans les données jusqu'ici (décembre). L'affectation des canaux n'est pas validée.
- **Énergie journalière.** `todayEnergy` ne correspond pas au bilan journalier de l'application. Statut hypothèse.
- **Compteurs journaliers du smart meter.** La remise à zéro à minuit UTC a été vérifiée en direct les 13 et 14 décembre 2026. Soutirage et injection utilisent `TOTAL` avec `last_reset = 00:00 UTC`; les anciennes statistiques négatives à long terme ne sont pas réécrites rétroactivement. Une valeur cumulée comme `19859 kWh` correspond à `19,859 MWh` et représente la base de compteur à vie, pas la consommation du jour ou de l'année.
- **Limite de sortie.** La valeur a changé entre les tests ; la cause est inconnue.
- **Valeurs en direct.** Le sens des valeurs SolarFlow en direct n'est pas validé.
- **Accès invité et partagé.** Vérifié par un test du mainteneur sur une instance en service, non reproductible à partir du dépôt.
- **Sessions.** Une session active par compte est observée dans les tests. Non vérifié indépendamment.
- **Transport MQTT.** TCP clair sur le port 1883 reste le mode de compatibilité. Le port 8883 est facultatif et fait un preflight des hôtes Zendure autorisés, de la RootCA privée épinglée, du leaf/issuer et des signatures RSA. Paho exige aussi une chaîne signée par la RootCA épinglée ; la vérification publique du nom d'hôte est désactivée, car le certificat live n'a pas de SAN DNS public. Le jeton de session reste l'identifiant client MQTT.
- **Pagination du chemin partagé.** Seule la première page des systèmes domestiques (50 entrées) est lue.
- **Jeton refusé dans le chemin partagé.** Il est traité comme un échec du chemin partagé (pause), et non comme un déclencheur de connexion.
- **Réponse non JSON à la liste d'appareils du consommateur.** Signalée comme « non joignable ».
- **Liste d'appareils vide.** Acceptée comme résultat valide. Toutes les entités deviennent indisponibles jusqu'à l'arrivée d'une liste contenant des appareils.
- **Messages en direct tardifs.** Un message transmis avant l'arrêt du flux peut encore être appliqué ensuite. Il reste visible 120 s au plus. Trouvé par la lecture du code ; non reproduit.
- **Avertissements répétés au démarrage du flux.** Un flux qui ne peut pas démarrer journalise un avertissement par interrogation.

## Documents associés

- [API.fr.md](API.fr.md) : points de terminaison du cloud, champs, broker MQTT, sessions.
- [entity-catalog.md](entity-catalog.fr.md) : statut et justification de chaque champ pour le SolarFlow 800 Pro2, et points ouverts.
- [FINDINGS.md](FINDINGS.fr.md) : journal des preuves et des mesures pour les données.
