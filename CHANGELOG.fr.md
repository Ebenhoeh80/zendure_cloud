# Journal des modifications

> English primary version: [CHANGELOG.md](CHANGELOG.md) · Deutsche Fassung: [CHANGELOG.de.md](CHANGELOG.de.md) · Version française: [CHANGELOG.fr.md](CHANGELOG.fr.md) · Versión en español: [CHANGELOG.es.md](CHANGELOG.es.md)

## [Unreleased]

- Durci la découverte des appareils partagés : un 401 reste une erreur d'authentification et déclenche la reauthentification ; les détails HEMS/systèmes partagés individuels malformés ou en échec ne suppriment plus les systèmes réussis.
- Ajouté la pagination HEMS/systèmes domestiques partagés jusqu'aux indicateurs de page/suivant ou à la fin d'une page de 50 éléments.
- Reconfiguration limitée au mot de passe afin qu'un compte existant ne semble pas modifiable alors qu'un changement de compte n'est pas pris en charge.
- Ajouté un retour sûr à l'intervalle de 60 secondes pour les options historiques malformées.
- Ajouté les contrôles de couverture des champs compteur/HEMS et corrigé les documents API/ingénierie, HEMS désactivé, HACS et température.
- Archivé les faits historiques du prédécesseur `Zendure-HAOS` : route développeur/capture MQTT, reconnaissance ADB et migration vers l'intégration HTTPS-only `zendure_cloud`, sans identifiants, numéros de série ni captures brutes.
- Corrigé la remise à zéro quotidienne de l'énergie du SolarFlow `sf_today_energy_kwh` : l'entité utilise désormais `SensorStateClass.TOTAL` avec `last_reset` à minuit UTC, comme les compteurs journaliers D0. La vérification live HAOS du 28 décembre 2026 a confirmé l'attribut de reset et empêché les chutes d'être interprétées comme une production SolarFlow négative.

## [2.1.0] - 2026-12-31

- `sf_output_power_w` et `sf_charge_power_w` restaurés depuis les champs de détail HTTPS (`outputPower`/`chargePower`) comme capteurs de diagnostic `hypothesis` désactivés par défaut, car les lectures en direct montraient 0 alors que la batterie signalait une puissance de charge.
- Ajout des capteurs en lecture seule des limites du système HEMS (`hems_charge_limit_w`, `hems_discharge_limit_w`, `hems_current_limit_a`) depuis `hems/system/detail` sur un appareil HEMS distinct ; les valeurs en direct correspondaient à l'application (limite de charge 1200 W, limite de décharge 800 W, 63 A). Une défaillance HEMS ne bloque pas l'interrogation du compteur ou du SolarFlow. L'ancien capteur binaire MQTT `sf_hems_active` reste indisponible sans équivalent HTTPS confirmé.

## [2.0.0] - 2026-12-30

- Suppression du flux MQTT en direct, du capteur binaire HEMS et des entités uniquement en direct `sf_output_power_w`/`sf_charge_power_w` après la revue du mainteneur, car le certificat du broker ne passe pas la vérification du nom d'hôte. L'intégration utilise désormais uniquement l'interrogation HTTPS du cloud (`iot_class: cloud_polling`) et n'a aucune dépendance d'exécution tierce. Les entités supprimées peuvent laisser des entrées orphelines dans le registre des entités ; supprimez-les manuellement.
- Ajout des wrappers WSL pour une validation Linux/`fcntl` reproductible, avec Python 3.14 et le pin de dépendance de test HAOS compatible.
- Ajout des diagnostics de setup retry et des régressions migration/dynamic-device/diagnostics.
- Ajout des gates de couverture de 95 % pour toute l'intégration et d'une pré-vérification de release pour la cohérence manifest/tag et des journaux de modifications localisés.
- Documentation du périmètre en lecture seule pour le D0 et de la revue de contrôle HEMS-aware du SolarFlow. Le D0 est explicitement traité comme un appareil de mesure sans requêtes d'écriture ; `socSet`, `minSoc` et `inverseMaxPower` ne sont identifiés que comme de futurs candidats de contrôle distincts. Aucun changement d'exécution.
- Suivis documentaires uniquement pour la version publiée `1.0.2` : statut de release actuel et checklist de pré-tag.

## [1.0.3] - 2026-12-22

- Durci le cycle MQTT live avec invalidation de génération de flux et expiration des valeurs live.
- Ajouté diagnostics de setup retry, recréation dynamique des appareils et régression TLS sans CERT_NONE.
- Ajouté cohérence de release, environnement WSL/HAOS et couverture d'intégration complète.
- Documenté le périmètre D0 en lecture seule et les limites de contrôle HEMS/SolarFlow.
- Aucun chemin d'écriture appareil ou de contrôle ajouté.

## [1.0.2] - 2026-12-17

- Vérification Paho de la chaîne TLS MQTT contre la RootCA privée Zendure EMQ; le fallback sans chiffrement uniquement a été retiré.
- README, sécurité, notes API/engineering, statut de préparation et traductions alignés avec le comportement TLS vérifié.
- Index public des prochaines étapes, procédure Windows/WSL et nettoyage de la documentation préparés.

## [1.0.1] - 2026-12-16

- Correction du manifeste Hassfest : suppression de cryptography comme dépendance d'intégration, déjà fourni par Home Assistant; métadonnées Gold conservées.

## [1.0.0] - 2026-12-16

- Première version stable en lecture seule : épinglage TLS MQTT live vérifié pour la RootCA privée EMQ de Zendure, soak live HAOS de 12 cycles et métadonnées de qualité Gold.
- L'état HEMS provient uniquement des battements MQTT `properties/energy` récents et expire après 60 secondes.
- La découverte HEMS désactivé reste stable via les endpoints de détail en lecture seule.

## [0.13.1] - 2026-12-16

- Correction des tests de régression du timeout HEMS et du registre du capteur binaire. Aucun changement de comportement d'exécution par rapport à 0.13.0.

## [0.13.0] - 2026-12-16

- Ajout d'un détecteur binaire `sf_hems_active` pour chaque SolarFlow. L'état est calculé uniquement à partir des battements MQTT `properties/energy` récents et passe à off après 60 secondes sans message.
- Correction : les appareils connus restent interrogés directement en lecture lorsque la découverte de compte ou HEMS omet SolarFlow après la désactivation d'« Ajouter au HEMS ».
- Améliorations sécurité/qualité : suppression des identifiants temporaires des diagnostics, validation mypy stricte et seuil de couverture client de 95 %.

## [0.12.0] - 2026-12-15

- Mode MQTT TLS facultatif sur le port 8883 ajouté. TCP clair sur le port 1883 reste le mode par défaut et compatible.
- Le test live a établi un transport chiffré sur 8883, mais la vérification du certificat n'a pas pu être prouvée. 0.12.0 utilise donc TLS sans vérification de certificat; ceci reste documenté comme risque de sécurité.
- Les identifiants MQTT et la surcouche live de 120 secondes restent inchangés. Aucun login App-Token, aucune écriture ni commande n'est ajoutée.


## [0.11.0] - 2026-12-15

- Entités en lecture seule par pack pour SOC, puissance, courant, état et chauffage (packs 1 à 8). Le champ `power` direct est privilégié ; sinon la puissance est dérivée de `batcur` signé × `totalVol / 100`. Aucun numéro de série de pack n'est exposé.
- Ajout du mapping HTTP/MQTT pour `packData`, conversion du courant signé 16 bits en ampères et statut d'évidence.
- La connexion par mot de passe reste la session HTTP complète; App-Token reste limité à la découverte/MQTT.

## [0.10.0] - 2026-12-15

- Ajout de surcouches MQTT pour SOC, limites SOC, PV, charge/décharge, entrée AC/réseau, sortie maison/off-grid, tensions de packs/cellules et temps restants lorsque les champs sont présents. Le détail HTTP reste la source complète; les valeurs live sont surimposées 120 secondes au maximum.
- Ajout d'entités en lecture seule pour le nombre de packs (`sf_pack_num`) et le temps d'entrée restant (`sf_remaining_input_min`), sans écriture.
- Qualité : couverture synthétique des champs et tests HTTP/MQTT live avec mot de passe verts; aucun login App-Token, commande d'écriture ni fonction de contrôle n'a été ajouté.

## [0.9.2] - 2026-12-15

- Correctif : les deux totaux journaliers du Smart Meter D0 utilisent désormais `SensorStateClass.TOTAL` avec un `last_reset` à minuit UTC (01:00 CET / 02:00 CEST). Les chutes observées autour de 1 h sont donc reconnues comme remise à zéro du jour, et non comme consommation négative. Le reset a été vérifié en direct les 13 et 14 décembre 2026 pour le soutirage et l'injection; les anciennes statistiques négatives ne sont pas réécrites rétroactivement. Les README et documents Engineering distinguent désormais les valeurs journalières des compteurs cumulatifs, afin qu'une valeur comme `19859 kWh` ne soit pas prise pour une consommation journalière ou annuelle.
- Correctif : les mesures du cloud acceptent désormais les chaînes numériques finies et rejettent les valeurs booléennes, vides, `NaN`, infinies positives ou négatives. Les clés d'entités et les identifiants uniques existants restent inchangés.

## [0.9.1] - 2026-12-14

- Quick wins : états de preuve de PV2/PV4, prise hors réseau et température du pack corrigés vers `derived`, marqueurs « non vérifié » retirés des noms propres des entités, et test des appareils dynamiques documenté dans les métadonnées de qualité.

## [0.9.0] - 2026-12-12

- La clé RSA publique du protocole de l'application Android Zendure est intégrée ; la configuration et la reconfiguration ne la demandent plus. Pour les entrées de version 1, la copie de clé est supprimée si elle correspond à la clé intégrée ; les anciennes clés personnalisées différentes sont conservées pour compatibilité. La clé publique fait partie du code public de l'intégration ; les identifiants du compte restent locaux. La clé provient du protocole de l'application version 7.2.0 ; les variantes d'autres plateformes ou régions n'ont pas été vérifiées indépendamment, et une rotation côté serveur peut nécessiter une mise à jour.
- La puissance d'entrée CA du SolarFlow (`gridInputPower`, `sf_grid_input_w`) est `derived` (dérivée), non vérifiée par l'appli : pendant une phase naturelle de charge le 2026-12-11 vers 16 h 38 min 20 s, elle affichait 1000 W contre environ 999,7 W à la prise de mesure. Activée par défaut pour les nouvelles installations ; les entrées existantes du registre conservent leur réglage. Ce n'est ni l'injection réseau ni le soutirage total du foyer ; la prise affiche des valeurs positives dans les deux sens et les autres modes restent non vérifiés.

- La sortie vers la maison (`outputHomePower`, `sf_home_power_w`) est vérifiée par une comparaison approximativement simultanée le 2026-12-11 vers 09 h 15 : appli 202 W, entité Home Assistant directe 203 W. Il s'agit de la sortie vers la maison, pas de la consommation totale ni de la puissance de la batterie seule ; cela ne confirme pas le sens du soutirage ou de l'injection réseau.

- La puissance PV totale (`solarInputPower`, `sf_pv_power_w`) est vérifiée sur la base d'une comparaison approximativement simultanée le 2026-12-11 vers 09 h 15 : appli 266 W, entité Home Assistant directe 270 W (recorder à 09 h 15 min 10 s). Activée par défaut pour les nouvelles installations ; les entrées existantes du registre conservent leur réglage. L'énergie PV reste intégrée à partir de PV1–PV4 et n'est pas encore comparée aux totaux journaliers de l'appli.

## [0.8.0] - 2026-12-11

- Nouveau : l'énergie PV totale est calculée à partir des quatre entrées PV et activée par défaut pour les nouvelles installations. Elle peut être choisie comme source solaire dans le tableau de bord énergie. La valeur est une estimation ; elle n'est pas encore comparée aux totaux journaliers de l'application.
- Modifié : l'énergie PV totale n'utilise plus `solarInputPower`, dont la signification n'est pas confirmée. Elle additionne PV1 à PV4 ; une entrée manquante compte pour 0 W. La mention « (non vérifié) » est retirée de son nom. Les clés d'entité et les identifiants uniques restent inchangés.
- Correctif : les totaux d'énergie sont enregistrés au moins toutes les 60 secondes, quel que soit l'intervalle d'interrogation ; auparavant, des intervalles courts pouvaient reporter l'enregistrement jusqu'à l'arrêt.

## [0.7.3] - 2026-12-11

- Correctif : un message en direct mal formé ne met plus fin à l'écoute MQTT ; des données de clé mal formées lèvent une erreur claire.
- Tests : les chemins d'erreur du flux MQTT, de l'analyse des clés et des pannes du cloud sont couverts.
- Qualité : un appareil qui apparaît après la configuration est ajouté sans rechargement (testé).

## [0.7.2] - 2026-12-11

- Les puissances PV2 et PV4 sont vérifiées par rapport à l'appli. La base est un relevé de l'appli le 2026-12-11 (heure non notée), qui indiquait 0 W pour les deux canaux ; l'intégration indiquait également 0 W. Les deux entités sont activées par défaut pour les nouvelles installations ; les entités existantes conservent leur réglage. Une comparaison à une valeur non nulle reste à faire. La somme PV reste une hypothèse.
- La mention « (non vérifié) » est retirée des noms « Puissance PV2 » et « Puissance PV4 ». Les clés des entités et les identifiants uniques ne changent pas.
- Documentation : le relevé de vérification ([FINDINGS.fr.md](docs/FINDINGS.fr.md), section 17) et le [catalogue des entités](docs/entity-catalog.fr.md) consignent PV2 et PV4 à 0 W. Le README les liste comme entrées PV vérifiées, avec la mention « 0 W au moment du relevé ».
- Correctif : une erreur de lecture temporaire ne remet plus les totaux d'énergie à zéro ; les totaux sont enregistrés avec un court délai et à l'arrêt.

## [0.7.1] - 2026-12-11

- Les puissances PV1 et PV3 sont vérifiées par rapport à l'appli : l'appli affiche 110 W pour PV1 et 125 W pour PV3, l'intégration 111 W et 126 W (2026-12-11, 09 h 12). Les deux entités sont activées par défaut. PV2 et PV4 restent des hypothèses, de même que la somme PV.
- Constat : la comparaison avec l'appli est documentée : pour chaque champ, l'heure du relevé, la valeur de l'appli, la valeur de l'intégration et l'écart. Voir [FINDINGS.fr.md](docs/FINDINGS.fr.md), section 17, et le [catalogue des entités](docs/entity-catalog.fr.md). Les totaux journaliers ne sont pas encore comparés.
- Correction : l'injection réseau de l'appli (2,8 kWh) ne correspond pas au compteur d'injection (0 kWh) ; point ouvert. La somme du soutirage réseau correspond à l'appli (29,03 kWh).

## [0.7.0] - 2026-12-11

- L'intervalle d'interrogation du cloud est réglable : Paramètres > Appareils et services > Zendure Cloud (read-only) > Configurer, champ « Intervalle d'interrogation ». Valeur par défaut : 60 secondes ; plage : 10 à 300 secondes. Des intervalles plus courts envoient davantage de requêtes au cloud Zendure.
- Totaux d'énergie calculés de la batterie pour le tableau de bord énergie : « Batterie chargée totale (calculée) » et « Batterie déchargée totale (calculée) ». Ils sont intégrés à partir de la puissance de la batterie entre deux interrogations (règle des trapèzes). Un écart de plus de 180 secondes n'est pas intégré, car la puissance pendant cet intervalle est inconnue. Le total d'énergie PV (calculé, non vérifié) est une hypothèse et est désactivé par défaut.
- Un appareil ne peut être supprimé que si le cloud ne le fournit plus.
- Les messages d'erreur utilisent des clés de traduction dans le bloc exceptions : ils sont donc traduisibles.
- Constat : certains identifiants d'entités existants ne correspondent pas à leur nom. La cause est une nomination ancienne. L'affectation des valeurs se fait par l'identifiant unique, pas par l'identifiant d'entité. Les identifiants restent inchangés pour que les automatisations ne cassent pas : `akku_ladeleistung` est la puissance de décharge de la batterie, `akku_entladeleistung` est la puissance de charge de la batterie, `netzeinspeisung` est la puissance d'entrée CA totale.
- Constat : le code d'état de la batterie 2 correspond de façon fiable à la décharge ; 1 apparaît aussi bien pendant la charge qu'au repos ; 0 n'a pas été observé. La valeur est affichée telle quelle, sous forme de nombre ; il n'y a pas de correspondance textuelle.
- Mesure : des intervalles d'interrogation de 10, 30 et 60 secondes ont été testés pendant 5 minutes chacun. Toutes les réponses étaient réussies. La fraîcheur des valeurs n'est pas établie par ce test.

## [0.6.0] - 2026-12-10

- Français et espagnol pour l'interface de l'intégration (configuration, entités, réparations, messages d'erreur) et pour tous les documents publics. L'anglais reste la version principale ; l'allemand, le français et l'espagnol ont un contenu équivalent. Les traductions sont produites par machine et n'ont pas encore été relues par des locuteurs natifs.
- Un test des traductions vérifie que chaque langue possède les mêmes clés que l'anglais.

## [0.5.1] - 2026-12-10

- Correction : l'entité de la deuxième prise hors réseau (`sf_off_grid_2_w`), ajoutée dans 0.3.0b1, était erronée. L'appareil ne possède qu'une seule prise hors réseau. L'entité est supprimée ; le test de configuration crée désormais 40 entités au lieu de 41. Une entité déjà créée reste dans le registre des entités comme indisponible et peut y être supprimée.
- La prise hors réseau (`sf_off_grid_w`, « Off-grid outlet ») est vérifiée : le mainteneur a confirmé que l'appareil possède une seule prise hors réseau, et le total journalier d'énergie de 179,51 Wh relevé dans l'application le 2026-12-10 a été consigné. Un total journalier d'énergie n'est pas une comparaison de valeurs de puissance ; cette comparaison reste ouverte. Pour les nouvelles installations, l'entité est activée par défaut ; les entrées existantes du registre conservent leur réglage.

## [0.5.0] - 2026-12-10

- Valeurs en direct via le courtier MQTT du cloud Zendure pour le Smart Meter et le SolarFlow, entre les interrogations toutes les 60 secondes. Lecture seule : l'intégration s'abonne uniquement et ne publie jamais rien.
- Accès partagé (invité ou famille) via le système domestique : la partie partagée est facultative. En cas d'échec, les appareils propres continuent de fonctionner et un message d'information est consigné, sans valeurs ni identifiants. La configuration avec un compte invité a été vérifiée par le mainteneur sur une instance Home Assistant en service ; cela ne peut pas être reproduit à partir du dépôt.
- Correctif : le message de configuration « aucun appareil trouvé » n'indique plus que l'accès invité n'est pas pris en charge. Il invite à vérifier l'accès au système.
- Correctif : la réparation liée à une nouvelle connexion est supprimée lorsque son entrée de configuration est supprimée.
- Robustesse : les réponses inattendues du cloud (par exemple une liste ou un nombre là où un objet est attendu) sont signalées comme erreurs d'API au lieu d'interrompre la mise à jour.
- Accès partagé : un échec est consigné une seule fois comme information et non à chaque interrogation ; la partie partagée est réessayée après 10 minutes. Les appareils propres continuent d'être mis à jour toutes les 60 secondes.
- Lorsque la requête de détail cloud d'un appareil échoue, celui-ci conserve ses dernières valeurs pendant 120 secondes au maximum. Ensuite, ses entités affichent « indisponible » au lieu de valeurs anciennes.
- Flux de la batterie nommés selon leur sens et justifiés. La puissance de charge (`outputPackPower`) est vérifiée par rapport à une valeur de l'application (11 W en charge) et concorde avec des projets externes. La puissance de décharge (`packInputPower`) est dérivée de projets externes et d'un événement de décharge mesuré, et n'a pas été comparée à l'application. La somme de puissance de la batterie (positive = charge) reste une hypothèse. Cela corrige les affirmations antérieures sur le sens de la batterie dans 0.3.0b2 et 0.3.0b3. La charge à partir du surplus photovoltaïque ou du réseau n'a pas encore été vérifiée.
- Les noms d'entité « Battery charge power », « Battery discharge power » et « Output to home » ne portent pas de marqueur « (non vérifié) », car leur statut est vérifié ou dérivé.
- Statuts alignés sur les preuves : les valeurs du compteur et les valeurs d'état de charge sont `derived`, car aucune comparaison avec l'application n'est documentée pour elles. La température de la batterie est `hypothesis` (unité non résolue) et désactivée par défaut pour les nouvelles installations. La puissance de charge reste `verified` (une comparaison avec l'application).
- Correction : l'énergie du jour (`todayEnergy`, Wh) est non vérifiée (hypothèse) et désactivée par défaut. Le statut « vérifié » de 0.3.0b3 était faux : le bilan journalier de l'application n'avait pas été reproduit.
- Modèle : « SolarFlow 800 Pro2 », correspondant au nom de l'appareil dans Home Assistant (auparavant « SolarFlow 800 Pro »).
- Les entités supprimées du registre des entités sont de nouveau créées lors de la mise à jour suivante, tant que l'appareil fournit leur valeur. Auparavant, elles ne revenaient qu'après un redémarrage.
- La plateforme capteur définit `PARALLEL_UPDATES = 0`.
- Accès partagé : la dernière liste réussie d'appareils partagés est conservée 3600 secondes au maximum (`SHARED_CACHE_MAX_S`). Pendant l'attente de 10 minutes, la partie partagée n'est pas demandée.
- Les erreurs sont isolées par appareil : une erreur d'API ou des données inattendues pour un appareil n'empêchent pas la mise à jour des autres appareils.
- Un refus de connexion arrête le flux MQTT en direct.
- Dépendance et connexion : nouvelle dépendance `paho-mqtt` 2.1.0. L'intégration ouvre une connexion TCP sortante vers le courtier MQTT du cloud sur le port 1883, sans TLS. La classe IoT est désormais `cloud_push` (auparavant `cloud_polling`).
- Documentation : les affirmations sur la session de l'application et les conditions d'utilisation sont présentées comme des observations ou comme non contrôlées. `info.md` contient des remarques de sécurité. La règle sur les mots de passe dans `CONTRIBUTING.md` correspond au code.

## [0.4.1] - 2026-12-10

Installable via HACS sans activer les versions bêta. Mêmes fonctions que 0.4.0-beta.1.

- La version est publiée comme version ordinaire, de sorte que HACS la propose par défaut.
- Configuration avec accès partagé (invité) vérifiée en direct avec le compte invité ; l'entrée du compte principal a été remplacée.

## [0.4.0-beta.1] - unreleased

Accès invité et accès famille, protection contre les appareils en double, un problème de réparation pour une nouvelle connexion, le nom complet du compte dans le titre et outils de qualité du projet.

- Les appareils partagés avec un compte sont trouvés via le système domestique (accès invité et accès famille). Les appareils propres et partagés sont fusionnés par identifiant d'appareil.
- Un problème de réparation apparaît lorsqu'une nouvelle connexion est nécessaire. La résolution ouvre la connexion.
- L'ajout d'un compte dont les appareils sont déjà configurés via une autre entrée est refusé avec un message clair.
- Le titre de l'entrée affiche le nom complet du compte. Les entrées existantes sont mises à jour au prochain démarrage.
- Qualité du projet : contrôles lint et format, workflow de publication des versions, documents de la communauté, modèles de tickets.

## [0.3.0b3] - unreleased

- Correction : le sens des flux de la batterie n'est pas validé. L'inversion de la v0.3.0b2 a été annulée ; les deux flux de la batterie portent des noms neutres (flux A, flux B). Les identifiants d'entité sont inchangés.
- Correctif : l'entité d'entrée réseau s'appelle « AC total input power », comme dans l'application.
- Correctif : l'énergie du jour est en Wh (vérifiée par rapport à l'application).
- Le titre de l'entrée affiche le nom complet du compte.

## [0.3.0b2] - unreleased

- Correctif : la charge et la décharge de la batterie étaient inversées. `outputPackPower` correspond à la charge, `packInputPower` à la décharge. La puissance de la batterie est positive pendant la charge. Les identifiants d'entité sont inchangés, les noms ont été mis à jour.

## [0.3.0b1] - 2026-12-10

Utilisation complète des données cloud du SolarFlow. Toutes les entités existantes conservent leurs identifiants.

- Nouvelles entités : puissance PV3 et PV4 (le cloud signale quatre entrées PV, `pvNum` = 4), nombre d'entrées PV, puissance de charge et de décharge de la batterie, sortie AC, DC et de l'onduleur, deuxième prise hors réseau, puissance maximale de charge et de décharge, énergie du jour, temps de sortie restant, tension de la batterie, tension de cellule la plus haute et la plus basse, micrologiciel de la batterie, ainsi que codes d'état et de défaut.
- Chaque champ de la réponse SolarFlow est soit mappé, soit listé avec un motif dans `mapping.py`. Un test impose cette règle, de sorte que les nouveaux champs du cloud sont signalés.
- Documenté dans `docs/entity-catalog.md`.

## [0.2.0b1] - 2026-12-10

Réécriture selon les pratiques actuelles de Home Assistant.

- Le client utilise la session aiohttp partagée de Home Assistant, avec un délai par requête. Cela corrige le blocage de la configuration lorsque la résolution de noms ou le réseau se bloque.
- Configuration, nouvelle connexion et reconfiguration (Settings, Devices and services, Zendure Cloud, Reconfigure) avec des messages d'erreur clairs.
- Les appareils apparaissent dans le registre des appareils avec leur modèle. Les entités utilisent des clés de traduction et des catégories d'entité. De nouveaux appareils sont ajoutés pendant que Home Assistant fonctionne.
- Téléchargement des diagnostics avec les identifiants de connexion et les identifiants d'appareil masqués.
- Les identifiants uniques reposent désormais sur l'appareil. Les entités des versions préliminaires antérieures ne sont pas migrées ; configurez à nouveau l'intégration si vous avez testé 0.1.0b1.

- Licence : Apache License 2.0 (`LICENSE`), avec un avertissement de non-responsabilité et une mention relative aux marques dans le README.
- Icône de marque : symbole d'éclair neutre propre, dans `custom_components/zendure_cloud/brand/` (aucun logo de fabricant).
- La connexion pendant la configuration et l'interrogation s'interrompt désormais après une limite de temps (65 s pour la configuration, 30 s par requête), au lieu d'attendre indéfiniment. La configuration affiche « impossible de joindre le cloud Zendure », et le journal indique l'étape qui s'est bloquée.

## [0.1.0b1] - 2026-12-10

Première bêta.

- Flux de configuration : compte, mot de passe et clé publique de l'application. Vérifie la clé, la connexion et la liste des appareils avant l'enregistrement.
- Nouvelle connexion lorsque le mot de passe change.
- Détection des appareils Smart Meter D0 et SolarFlow 800 Pro.
- 21 capteurs avec un attribut `evidence_status` (`verified`, `derived`, `hypothesis`). Les flux de puissance non vérifiés sont désactivés par défaut.
- Interrogation toutes les 60 secondes avec une session par compte.
- Lecture seule : aucune requête d'écriture ou de commande.
- Tests : bibliothèque client (cryptographie, mappage, chemins d'erreur de l'API, analyseur MQTT) et tests d'intégration Home Assistant (flux de configuration, configuration, hypothèses désactivées, nouvelle connexion).
- Limites connues : la remise à zéro quotidienne des compteurs journaliers du compteur n'a pas encore été observée. Les valeurs PV, batterie, réseau et domicile ne sont pas validées.
</content>
