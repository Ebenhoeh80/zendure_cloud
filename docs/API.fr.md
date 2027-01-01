# API cloud de Zendure, telle qu'utilisée par l'intégration

> **Preuve historique :** Cette page documente l'état à sa date d'origine. Le flux MQTT en direct, le capteur binaire HEMS et les entités uniquement en direct `sf_output_power_w`/`sf_charge_power_w` ont été supprimés le 2026-12-29 ; l'intégration utilise désormais uniquement l'interrogation HTTPS du cloud.

> English primary version: [API.md](API.md) · Deutsche Fassung: [API.de.md](API.de.md) · Version française: [API.fr.md](API.fr.md) · Versión en español: [API.es.md](API.es.md)

Architecture et gestion des défaillances : [ENGINEERING.fr.md](ENGINEERING.fr.md).

Cette page décrit la partie de l'interface cloud de Zendure que l'intégration utilise. Elle s'adresse aux utilisateurs qui veulent savoir ce qui quitte leur instance Home Assistant, et aux contributeurs qui travaillent sur le client. Ce n'est pas une spécification du service Zendure.

## 1. Périmètre

- L'intégration ne communique qu'avec le cloud Zendure : HTTPS pour les données de compte et d'appareils, et le broker MQTT du cloud pour les valeurs en direct.
- L'interface cloud n'est **pas documentée officiellement** par Zendure. Elle peut changer sans préavis, et un changement peut casser l'intégration.
- Le client suit la structure des requêtes de l'application Android de Zendure. L'intégration n'utilise pas l'application elle-même.
- **L'intégration n'appelle que des points de terminaison en lecture.** Les autres points de terminaison, y compris ceux qui modifient des réglages, ne sont pas documentés ici.
- Ce projet ne vérifie pas si les conditions d'utilisation autorisent les accès automatisés.

## 2. Transport et URL de base

- Toutes les requêtes HTTP utilisent HTTPS et la méthode POST, avec un corps vide ou un corps JSON.
- URL de base par défaut : `https://app.zendure.tech/v2/`. Le chemin de chaque point de terminaison y est ajouté.
- La réponse de connexion peut désigner un serveur régional (`serverNodeUrl`). L'intégration ne l'utilise que si elle commence par `https://`. Sinon, l'URL de base par défaut est conservée.
- Délai : 30 s par requête (`REQUEST_TIMEOUT_S`).
- Les réponses sont lues en UTF-8 et doivent être un objet JSON.

## 3. Conventions des requêtes

### En-têtes

Seuls les noms d'en-têtes sont listés ici. Les valeurs sont définies par le client.

| En-tête | Rôle |
|---|---|
| `Accept-Language` | Langue des messages du serveur. |
| `appVersion` | Version de l'application déclarée par la requête. Fait partie des données signées. |
| `timestamps` | Heure de la requête en temps Unix, en secondes. Fait partie des données signées. |
| `sign` | Signature de la requête. Elle est dérivée de la version de l'application, du chemin et de l'horodatage. La procédure n'est pas documentée ici. |
| `style` | Valeur fixe envoyée avec chaque requête. Rôle non établi. |
| `Blade-Auth` | Jeton de session en tant que jeton porteur. Envoyé avec chaque requête, sauf la connexion. |
| `Content-Type` | JSON, uniquement lorsqu'un corps est envoyé. |

### Enveloppe de réponse

Chaque réponse est un objet JSON avec les champs `code`, `msg` et `data`.

| Condition | Comportement du client |
|---|---|
| HTTP 401, ou `code` 401 | Session non acceptée. Le client lève une erreur d'authentification. |
| Autre statut HTTP 400 ou plus | Erreur avec le statut HTTP. |
| `code` 200 | Succès. `data` est utilisé. |
| Tout autre `code` | Erreur avec le code. Le message du serveur n'est pas journalisé. |
| Pas du JSON, ou pas un objet JSON | Erreur sans code. |
| Délai d'attente dépassé ou erreur réseau | Erreur sans code. |

## 4. Points de terminaison utilisés

Les chemins sont relatifs à l'URL de base. Les champs lus sont listés dans cette section et dans les sections 5 et 6.

| Chemin | Rôle | Requête | Champs de réponse utilisés | Comptes invités et partagés |
|---|---|---|---|---|
| `auth/app/token` | Connexion avec le compte et le mot de passe. | Compte, mot de passe, type d'application `Android`, type de grant `password`, locataire vide. | `accessToken`, `serverNodeUrl`, `userId`, `iotUrl`, `iotUserName`, `iotPassword`. | Même requête pour chaque type de compte. Aucun chemin de code distinct. |
| `productModule/device/queryDeviceListByConsumerId` | Appareils du compte. | Aucun corps. | Éléments de la liste : `id`, `productType`, `standard`, `productKey`, `deviceKey`, et l'un de `name`, `deviceName`, `productName`. | Non observé séparément. Les résultats sont fusionnés avec le chemin partagé par identifiant d'appareil. |
| `hems/system/list` | Systèmes domestiques, première page. | `pageNum` 1, `pageSize` 50. | `records` (ou la liste elle-même) : `id` de chaque système. | Trouve les systèmes partagés avec le compte. Test du mainteneur sur une instance en service : le compte invité et le compte principal voient le même système. Non reproductible à partir du dépôt. |
| `hems/system/detail` | Appareils et réglages d'un système domestique. | `id` (identifiant du système). | `id`, `chargeLimit`, `dischargeLimit`, `currentLimit` et `deviceList` : `deviceId`, `productType`, `standard`, `productKey`, `deviceKey` et champs de nom. | Comme ci-dessus : mêmes identifiants d'appareils dans le test du mainteneur. |
| `device/solarFlow/detail` | Valeurs d'un appareil SolarFlow. | `deviceId`. | Champs de la section 5. | Demandé avec l'identifiant d'appareil, pour les appareils partagés comme pour les appareils propres. Signalé comme fonctionnel pour les appareils partagés dans un test du mainteneur. Aucune réponse n'est consignée dans le dépôt (non vérifié). |
| `device/ct/circuit/detail` | Valeurs d'un smart meter. | `deviceId`. | `totalPower`, `totalActiveEnergy`, `totalReverseEnergy`, `circuits` (section 5). | Comme ci-dessus (non vérifié). |

La réponse de connexion fournit aussi `userId`. L'intégration l'utilise comme identifiant unique de l'entrée de configuration.

La réponse de connexion contient `accessToken` (le jeton de session) et `iotPassword`. Le mot de passe du broker MQTT est renvoyé chiffré. L'intégration le traite avec la clé RSA publique intégrée du protocole de l'application Android Zendure. Cette clé est une donnée publique du protocole, pas un identifiant de compte ; la méthode n'est pas documentée ici.

## 5. Référence des champs

Les valeurs de statut suivent [entity-catalog.md](entity-catalog.fr.md) et `client/mapping.py`. « Brut » désigne la valeur telle qu'envoyée par le cloud. Les unités des valeurs brutes sont déduites de la mise à l'échelle dans le code, sauf indication contraire.

### Smart meter (`device/ct/circuit/detail`, et le rapport MQTT)

| Champ | Unité brute et mise à l'échelle | Clé d'entité | Statut |
|---|---|---|---|
| `totalPower` | W | `meter_power_w` | dérivé |
| `totalActiveEnergy` | Divisé par 1000, affiché en kWh | `meter_energy_total_kwh` | dérivé |
| `totalReverseEnergy` | Divisé par 1000, affiché en kWh | `meter_export_total_kwh` | dérivé |
| `circuits[].circuitNo` avec `circuits[].gridPower` | W, par circuit de 1 à 3 | `meter_phase1_w` à `meter_phase3_w` | dérivé |
| `circuits[].gridEnergy` (somme de tous les circuits) | Divisé par 1000, affiché en kWh | `meter_energy_today_kwh` | dérivé. Remise à zéro observée à minuit UTC (01:00 CET / 02:00 CEST). |
| `circuits[].reverseEnergy` (somme de tous les circuits) | Divisé par 1000, affiché en kWh | `meter_export_today_kwh` | dérivé. Remise à zéro observée à minuit UTC (01:00 CET / 02:00 CEST). |

### SolarFlow (`device/solarFlow/detail`)

| Champ | Unité brute et mise à l'échelle | Clé d'entité | Statut |
|---|---|---|---|
| `electricLevel` | % | `sf_soc_percent` | dérivé |
| `minSoc` | Divisé par 10, affiché en % | `sf_soc_min_percent` | dérivé |
| `socSet` | Divisé par 10, affiché en % | `sf_soc_set_percent` | dérivé |
| `packDataList[].maxTemp` | Divisé par 10, affiché en °C. Valeur la plus élevée de tous les packs. | `sf_pack_temperature_c` | dérivé (unité plausible d'après la formule locale avec décalage, non confirmée par l'appli) |
| `outputLimit` | W | `sf_output_limit_w` | dérivé |
| `inverseMaxPower` | W | `sf_inverse_max_power_w` | dérivé |
| `outputPower` | W | `sf_output_power_w` | hypothesis (restauré depuis HTTPS le 2026-12-31 ; valeur en direct 0 pendant la charge ; diagnostic et désactivé par défaut) |
| `chargePower` | W | `sf_charge_power_w` | hypothesis (restauré depuis HTTPS le 2026-12-31 ; valeur en direct 0 pendant la charge ; diagnostic et désactivé par défaut) |
| `pvNum` | Nombre | `sf_pv_num` | dérivé |
| `solarInputPower` | W | `sf_pv_power_w` | vérifié (une comparaison approximativement simultanée avec l'appli le 2026-12-11 vers 09 h 15 : 266 W contre 270 W pour l'entité directe ; recorder à 09 h 15 min 10 s) |
| `pvPower1`, `pvPower3` | W | `sf_pv1_power_w`, `sf_pv3_power_w` | vérifié (un relevé de l'appli, 2026-12-11) |
| `pvPower2`, `pvPower4` | W | `sf_pv2_power_w`, `sf_pv4_power_w` | dérivé (0 W confirmé, valeurs non nulles pas encore comparées, 2026-12-11) |
| `outputPackPower` (flux A) | W. Puissance de charge. | `sf_pack_output_power_w` | vérifié (une comparaison avec l'application) |
| `packInputPower` (flux B) | W. Puissance de décharge. | `sf_pack_input_power_w` | dérivé |
| Flux A moins flux B | W. Positive pendant la charge. | `sf_battery_power_w` | hypothèse |
| `gridInputPower` | W. Entrée CA du SolarFlow, pas injection réseau ni soutirage total du foyer. | `sf_grid_input_w` | dérivé (une observation de charge le 2026-12-11 vers 16 h 38 min 20 s : 1000 W contre environ 999,7 W à la prise de mesure ; pas de comparaison avec l'appli) |
| `outputHomePower` | W. Sortie vers la maison, pas consommation totale ni puissance de la batterie seule. | `sf_home_power_w` | vérifié (une comparaison approximativement simultanée avec l'appli le 2026-12-11 vers 09 h 15 : 202 W contre 203 W de l'entité HA directe ; pas de vérification du sens réseau) |
| `gridOffPower` | W | `sf_off_grid_w` | dérivé (preuve liée à l'appareil et à l'énergie journalière ; aucun relevé de puissance) |
| `gridOffPower2` | W | non attribué | absent de cet appareil |
| `acOutputPower` | W | `sf_ac_output_power_w` | hypothèse |
| `dcOutputPower` | W | `sf_dc_output_power_w` | hypothèse |
| `invOutputPower` | W | `sf_inverter_output_power_w` | hypothèse |
| `chargeAvailPower` | W | `sf_charge_available_w` | hypothèse |
| `dischargeAvailPower` | W | `sf_discharge_available_w` | hypothèse |
| `todayEnergy` | Wh | `sf_today_energy_kwh` | hypothèse |
| `remainOutTime` | Minutes supposées. 59940 signifie aucune estimation. | `sf_remaining_output_min` | hypothèse |
| `remainInputTime` | Minutes supposées. 59940 signifie aucune estimation. | `sf_remaining_input_min` | hypothèse |
| `packNum` | Nombre de packs de batterie rapporté par le cloud. | `sf_pack_num` | dérivé |
| `packState` | Code, signification non établie | `sf_pack_state` | hypothèse |
| `gridState` | Code, signification non établie | `sf_grid_state` | hypothèse |
| `faultLevel` | Code, signification non établie | `sf_fault_level` | hypothèse |
| `packDataList[0].totalVol` | Divisé par 100, affiché en V | `sf_pack_voltage_v` | dérivé |
| `packDataList[0].maxVol` | Divisé par 100, affiché en V par cellule | `sf_cell_max_voltage_v` | dérivé |
| `packDataList[0].minVol` | Divisé par 100, affiché en V par cellule | `sf_cell_min_voltage_v` | dérivé |
| `packDataList[n].socLevel` | Pourcentage | `sf_pack<n>_soc_percent` | dérivé |
| `packDataList[n].power` ou `batcur × totalVol / 100` | W | `sf_pack<n>_power_w` | dérivé |
| `packDataList[n].batcur` | Valeur brute signée 16 bits divisée par 10, en A | `sf_pack<n>_current_a` | dérivé |
| `packDataList[n].state` | 0 veille, 1 charge, 2 décharge | `sf_pack<n>_state` | dérivé |
| `packDataList[n].heatState` | 0 arrêt, 1 marche | `sf_pack<n>_heat_state` | dérivé |

### Système HEMS (`hems/system/detail`)

| Champ | Unité brute et mise à l'échelle | Clé d'entité | Statut |
|---|---|---|---|
| `id` | Identifiant du système pour associer l'appareil HEMS | aucune (identifiant d'appareil uniquement, pas une entité) | vérifié dans la réponse de détail en direct |
| `chargeLimit` | W | `hems_charge_limit_w` | vérifié (1200 W en direct ; correspond au relevé de l'appli du 2026-12-10) |
| `dischargeLimit` | W | `hems_discharge_limit_w` | vérifié (800 W en direct ; correspond au relevé de l'appli du 2026-12-10) |
| `currentLimit` | A | `hems_current_limit_a` | vérifié (63 A en direct ; correspond au relevé de l'appli du 2026-12-10) |

Le résumé de la liste HEMS contient des valeurs nulles ; l'intégration lit ces champs dans `hems/system/detail`. Seuls ces trois réglages sont exposés comme capteurs de diagnostic en lecture seule sur un appareil HEMS séparé ; aucun identifiant, tarif, emplacement ou chemin d'écriture n'est exposé.

L'entrée CA du SolarFlow est activée par défaut pour les nouvelles installations ; les entrées existantes du registre conservent leur réglage. La prise de mesure affiche des valeurs positives dans les deux sens ; cette seule observation de charge ne valide pas les autres modes.

La puissance PV totale est activée par défaut pour les nouvelles installations ; les entrées existantes du registre conservent leur réglage. L'énergie PV calculée séparément intègre PV1–PV4, pas `solarInputPower` ; la comparaison journalière et les comparaisons de PV2 et PV4 à des valeurs non nulles restent ouvertes. L'ancien instantané à 11 W avec PV1–PV4 à 0 W reste inexpliqué.

Les tensions ne sont lues que dans le premier pack. Tout autre champ numérique ou booléen de la réponse SolarFlow figure dans ce tableau ou est listé avec sa justification dans [entity-catalog.md](entity-catalog.fr.md). Un test impose cela pour chaque nouveau champ.

Les numéros de série, les clés d'appareil et les adresses réseau ne sont jamais enregistrés comme entités.

## 6. Broker MQTT

- **Liaison.** Hôte issu de `iotUrl`, port 1883 par défaut en TCP clair. Le port 8883 est facultatif. Lorsqu'il est activé, le client fait un preflight de l'hôte, de la RootCA privée, du leaf/issuer et des signatures, puis exige une chaîne signée par la RootCA Zendure épinglée. Comme le certificat live n'a pas de SAN DNS public, la vérification publique du nom d'hôte est désactivée après le preflight séparé.
- **Identifiants.** Nom d'utilisateur issu de `iotUserName`. Mot de passe issu de `iotPassword`, déchiffré comme décrit à la section 4. L'identifiant client est le jeton de session. Le jeton est donc transmis en clair avec la connexion. Le fait que le broker le journalise n'est pas vérifié.
- **Keepalive et reconnexion.** Keepalive de 30 s. Après une perte de connexion, paho attend entre 1 s et 300 s avant de réessayer.
- **Sens.** L'intégration ne fait que s'abonner. Elle ne publie jamais.
- **Topics.** Construits à partir de la clé de produit et de la clé d'appareil de chaque appareil pris en charge dans la liste d'appareils :
  - Smart meter : `/<productKey>/<deviceKey>/properties/report`
  - SolarFlow : `/<productKey>/<deviceKey>/properties/energy`
- **Charge utile.** Un objet JSON. L'intégration lit deux clés :
  - `properties` : un objet avec les valeurs. Smart meter : `totalPower`, `totalActiveEnergy`. Topic énergie de SolarFlow : `outputPower`, `chargePower`.
  - `circuits` : une liste d'objets avec `phase` et `p` (rapport du smart meter uniquement). Les autres entrées sont ignorées.
  - Les autres clés d'un message sont ignorées.
- **Échec.** Un message qui n'est pas du JSON ou pas un objet JSON est ignoré.

## 7. Sessions

- Le client se connecte une fois par session et réutilise le jeton de session pour toutes les requêtes.
- Une nouvelle connexion n'a lieu que lorsque la session est refusée (HTTP ou code 401). Le coordinateur relance l'interrogation une fois après une nouvelle connexion. Si elle est aussi refusée, le mot de passe enregistré est considéré comme invalide et le flux de réauthentification démarre.
- **Observé :** lors des tests, la connexion via l'intégration a déconnecté l'application Zendure du téléphone. Cela suggère une session active par compte. Non vérifié indépendamment. Le cloud ne le documente pas.
- Le jeton de session est conservé en mémoire. Le mot de passe du compte est enregistré dans l'entrée de configuration ; la clé publique de l'application est intégrée au code. Pour les entrées version 1, la copie de clé est supprimée si elle correspond à la clé intégrée ; les anciennes clés personnalisées différentes sont conservées pour compatibilité. [SECURITY.fr.md](../SECURITY.fr.md) décrit le modèle de sécurité.

## 8. Accès partagé

- Les appareils propres proviennent de la liste d'appareils du consommateur.
- Les appareils partagés proviennent des systèmes domestiques : la liste des systèmes (première page) et, pour chaque système, la liste des appareils de son détail. Les appareils partagés sont fusionnés avec les appareils propres par identifiant d'appareil. La première occurrence l'emporte, et les appareils propres viennent en premier.
- **Test du mainteneur (non reproductible à partir du dépôt) :** le compte invité et le compte principal voient le même système domestique et les mêmes identifiants d'appareils.
- **Échec du chemin partagé :** une erreur d'authentification sur le chemin partagé est traitée comme un échec de ce chemin. Elle ne déclenche pas de connexion. Détails dans [ENGINEERING.fr.md](ENGINEERING.fr.md), section 4.
- **Protection contre les doublons :** le flux de configuration refuse une seconde entrée pour des appareils déjà utilisés par une autre entrée. La vérification n'a lieu que dans l'étape utilisateur.
- **Fallback de découverte HEMS désactivé (revérifié en direct le 2027-01-01 sur la v2.1.0) :** lorsque **Ajouter au HEMS** est désactivé dans l'application Zendure, la découverte Zendure peut omettre un SolarFlow précédemment connu des listes de compte ou de systèmes domestiques. Le coordinateur fusionne la liste active avec les appareils pris en charge récupérés du registre d'appareils de Home Assistant et interroge `device/solarFlow/detail` directement par ID d'appareil. Ce processus est en lecture seule, n'utilise ni protocole local ni point de terminaison d'écriture et ne conserve les entités existantes que tant que l'accès direct au détail réussit (limite générale de maintien : 120 s). Lors du readback du 2027-01-01, les 55 entités sont restées disponibles pendant plus de 14 heures ; les valeurs SolarFlow et compteur se sont mises à jour et `hems/system/detail` a continué de fournir les trois valeurs limites HEMS. L'état de l'interrupteur HEMS par appareil provient de l'application et est déclaré par l'utilisateur ; le readback observe le résultat dans Home Assistant. Voir [HEMS_OFF_LIVE_VERIFICATION.md](HEMS_OFF_LIVE_VERIFICATION.md).

## 9. Limites et comportement

| Élément | Valeur |
|---|---|
| Intervalle d'interrogation du cloud | 60 s par défaut, réglable de 10 s à 300 s (`DEFAULT_POLL_INTERVAL_S`, `MIN_POLL_INTERVAL_S`, `MAX_POLL_INTERVAL_S`) |
| Requêtes par interrogation | Normalement 2 + S + D. S est le nombre de systèmes domestiques de la première page, D le nombre d'appareils pris en charge. Pendant la pause du chemin partagé : 1 + D. |
| Délai par requête | 30 s |
| Durée totale de la validation de la configuration | 65 s |
| Pause du chemin partagé après un échec | 600 s |
| Cache des appareils partagés après un échec | 3600 s au plus |
| Conservation des valeurs d'un appareil en échec | 120 s au plus |
| Limite d'âge des valeurs MQTT en direct | 120 s |
| Délai de reconnexion MQTT | Entre 1 s et 300 s |

L'interrogation n'a pas de backoff propre. Après une interrogation échouée, la suivante suit l'intervalle habituel. Les nombres de requêtes sont déduits du code et non mesurés.

## 10. Volontairement non documenté

- **Autres points de terminaison.** L'intégration n'appelle que des points de terminaison en lecture. Les points de terminaison qui modifient les réglages des appareils ou servent à d'autres actions ne sont pas documentés.
- **Détails cryptographiques.** La construction de la signature et l'algorithme de déchiffrement du mot de passe du broker ne sont pas documentés. La clé publique intégrée est décrite ci-dessus ; aucune clé privée ou propre à un compte n'est incluse.
- **Commande des appareils.** La commande des appareils ne fait pas partie de cette intégration et n'est pas décrite.
- **Vérification des chemins d'écriture (statique, 2027-01-01, v2.1.0).** `client/api.py` définit six constantes de point de terminaison : la connexion et cinq points de terminaison de lecture. La méthode HTTP `POST` est le transport des requêtes signées, pas une opération d'écriture. L'intégration n'enregistre aucun service, n'expose que des entités capteur et ne comporte ni commande d'appareil, ni publication MQTT, ni méthode d'écriture. Les futurs candidats d'écriture possibles sont examinés dans [CONTROL_SCOPE.md](CONTROL_SCOPE.md).

## Documents associés

- [ENGINEERING.fr.md](ENGINEERING.fr.md) : architecture, temporisation, modes de défaillance, contrôles qualité.
- [entity-catalog.md](entity-catalog.fr.md) : statut et justification de chaque champ, et points ouverts.
- [FINDINGS.md](FINDINGS.fr.md) : journal des preuves et des mesures pour les données.
