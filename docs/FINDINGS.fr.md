# Constats : ce que montrent les données du cloud Zendure

> **Preuve historique :** Cette page documente l'état à sa date d'origine. Le flux MQTT en direct, le capteur binaire HEMS et les entités uniquement en direct `sf_output_power_w`/`sf_charge_power_w` ont été supprimés le 2026-12-29 ; l'intégration utilise désormais uniquement l'interrogation HTTPS du cloud. Mise à jour du 2026-12-31 : `sf_output_power_w` et `sf_charge_power_w` sont restaurés à partir des champs de détail HTTPS (`outputPower`/`chargePower`) comme capteurs de diagnostic `hypothesis` désactivés par défaut ; les limites HEMS en lecture seule (`chargeLimit`, `dischargeLimit`, `currentLimit`) sont exposées sur un appareil HEMS séparé.

> English primary version: [FINDINGS.md](FINDINGS.md) · Deutsche Fassung: [FINDINGS.de.md](FINDINGS.de.md) · Version française: this page · Versión en español: [FINDINGS.es.md](FINDINGS.es.md)

État : 2026-12-11. Les mesures datent du 2026-12-10, sauf indication de date contraire. Elles proviennent d'une seule installation : un SolarFlow 800 Pro2 et un Smart Meter D0. Liens : [ENGINEERING.md](ENGINEERING.fr.md), [API.md](API.fr.md), [entity-catalog.fr.md](entity-catalog.fr.md), [CHANGELOG.md](../CHANGELOG.fr.md).

Cette page consigne ce que montrent les données du cloud Zendure dans l'intégration, comment nous le savons et ce qui reste ouvert. Chaque champ porte le même statut que dans l'intégration (`evidence_status`). La section 3 définit les statuts.

> **Avertissement.** Rien de cette page n'est calibré. N'utilisez pas de valeurs `hypothesis` (hypothèse) dans les automatisations.

## 1. Résumé

| Domaine | Niveau | Justification en bref |
|---|---|---|
| Charge de la batterie (`outputPackPower`) | Sûr : `verified` (vérifié) | Un relevé de l'appli de 11 W pendant la charge. Neuf autres projets concordent sur le sens. |
| Décharge de la batterie (`packInputPower`) | Probable : `derived` (dérivé) | Sept autres projets concordent sur le sens. Un événement mesuré à 799 W. Aucune comparaison avec l'appli. |
| Puissance nette de la batterie (somme) | Ouvert : `hypothesis` (hypothèse) | Convention de signe non confirmée. |
| État de charge, minimum et cible | Probable : `derived` (dérivé) | Échelle de 0,1 % cohérente avec les données. Aucune comparaison avec l'appli documentée. |
| Tension de la batterie (`totalVol`) | Probable : `derived` (dérivé) | Échelle de 0,01 V. Cohérente avec les valeurs des cellules et avec la chute de tension lors de l'événement de décharge. |
| Sortie vers la maison (`outputHomePower`) | Sûr : `verified` (vérifié) | Une comparaison approximative le 2026-12-11 vers 09 h 15 : appli 202 W, entité HA directe 203 W. Pas la consommation totale ni la puissance de la batterie seule. |
| Intégrale du compteur (smart meter) | Probable : `derived` (dérivé) | L'intégrale sur environ 10 minutes se situe à -5 % près du compteur d'énergie. |
| Nombre d'entrées PV (`pvNum`) | Probable : `derived` (dérivé) | Constant à 4 dans tous les relevés. Aucune autre source ne nomme la clé. |
| Puissance PV1 et PV3 | Sûr : `verified` (vérifié) | Une comparaison avec l'appli le 2026-12-11 à 09 h 12 (110 contre 111 W ; 125 contre 126 W). Section 17. |
| Puissance PV2 et PV4 | Probable : `derived` (dérivé), à 0 W seulement | Un relevé de l'appli le 2026-12-11 (heure non notée) indiquait 0 W, l'intégration 0 W. Pas encore comparé à une valeur non nulle. Section 17. |
| Puissance PV totale (`solarInputPower`) | Sûr : `verified` (vérifié) | Une comparaison approximativement simultanée : appli 266 W, entité HA directe 270 W le 2026-12-11 vers 09 h 15 ; recorder à 09 h 15 min 10 s. Section 17. |
| Température du pack (`pack.maxTemp`) | Probable : `derived` (dérivé) | Unité plausible d'après la formule locale avec décalage. Non confirmée par l'appli. |
| Énergie du jour (`todayEnergy`) | Ouvert : `hypothesis` (hypothèse) | Correspond à une valeur de l'appli. Constante pendant une décharge. Bilan journalier de l'appli non reproduit. |
| Temps de sortie restant (`remainOutTime`) | Ouvert : `hypothesis` (hypothèse) | Unité (minutes) indiquée uniquement par d'autres projets. |
| Entrée CA du SolarFlow (`gridInputPower`) | Probable : `derived` (dérivé) | Une phase de charge le 2026-12-11 vers 16 h 38 min 20 s : 1000 W contre environ 999,7 W à la prise de mesure. Pas de comparaison avec l'appli ; autres modes ouverts. |
| Sorties CA/CC | Ouvert : `hypothesis` (hypothèse) | Nulles dans les relevés antérieurs. |
| Prise hors réseau (`gridOffPower`) | Probable : `derived` (dérivé) | L'appareil a une prise hors réseau et un total journalier de l'appli de 179,51 Wh le 2026-12-10. Aucun relevé de puissance n'a été effectué. Voir la section 7. |
| Limites et tarif (4 réglages) | Sûr : `verified` (vérifié) | Mêmes valeurs dans l'appli et dans le cloud le 2026-12-10. |
| Interrupteur d'export « off » | Probable : `derived` (dérivé) | Les valeurs du cloud correspondent à « off ». L'interrupteur n'a pas été testé. |
| Nom du modèle | Probable : `derived` (dérivé) | Repris du nom de l'appareil. La réponse ne contient pas de champ modèle. |
| Codes d'état (`packState`) | Ouvert : `hypothesis` (hypothèse) | Le code 2 correspond à la décharge dans les observations. Le code 1 apparaît aussi au repos. Le code 0 n'a pas été observé. Voir la section 13. |
| Intervalles d'interrogation 10, 30 et 60 s | Mesuré | Toutes les réponses HTTP 200. Aucune limitation observée. Fraîcheur des valeurs non établie. Voir la section 14. |
| Totaux d'énergie de la batterie (calculés) | Probable : `derived` (dérivé) | Intégrés à partir de la puissance de la batterie entre deux interrogations. Estimation avec erreur d'échantillonnage. Voir la section 15. |

## 2. Méthode

### Sources

| Source | Utilisée pour |
|---|---|
| Cloud HTTP, lecture seule | Détails de l'appareil, une requête par minute (même intervalle que l'intégration) |
| Cloud MQTT, lecture seule | Messages d'énergie en direct du SolarFlow et rapports en direct du compteur. L'intégration ne fait que s'abonner. |
| Projets et documents publics | Noms de champs, unités, échelles et conventions de signe (liste ci-dessous) |
| Relevés de l'appli par le titulaire du compte | Bilan journalier et réglages, notés à la main avec date et heure approximative |
| Analyse statique de l'appli Zendure | Non utilisée comme preuve dans ce document |

Projets et documents publics :

| Projet | Utilisé pour |
|---|---|
| [Zendure/developer-device-data-report](https://github.com/Zendure/developer-device-data-report) | Documentation officielle du MQTT cloud : noms de champs et unités |
| [Zendure/Zendure-HA](https://github.com/Zendure/Zendure-HA) | Intégration officielle Home Assistant : correspondance des champs et signe de la valeur nette |
| [PHPGangsta/zendure-exporter](https://github.com/PHPGangsta/zendure-exporter) | Liste des propriétés (copie d'un document du fabricant daté du 2026-01-04) et spécification des métriques |
| [epicRE/zendure_ble](https://github.com/epicRE/zendure_ble) | Documentation du protocole : sens et échelle des champs |
| [Gielz1986/Zendure-HA-zenSDK](https://github.com/Gielz1986/Zendure-HA-zenSDK) | Paquet Home Assistant : échelle des champs |
| [nograx/ioBroker.zendure-solarflow](https://github.com/nograx/ioBroker.zendure-solarflow) | Adaptateur ioBroker : noms de champs, échelles et valeurs de commande |
| [arselzer/solarflow-homeassistant](https://github.com/arselzer/solarflow-homeassistant) | Configuration Home Assistant pour le 800 Pro : sens des champs. Une affirmation est discutée à la section 11. |
| [JVmaisGpeur/ha-zendure-solarflow-local](https://github.com/JVmaisGpeur/ha-zendure-solarflow-local) | Capteurs Home Assistant : sens et échelle des champs |
| [Schwippser/Solarflow-mqtt-HA](https://github.com/Schwippser/Solarflow-mqtt-HA) | Configuration MQTT : noms de champs et échelles |
| [windsurf/hassio-zendure-restapi](https://github.com/windsurf/hassio-zendure-restapi) | Intégration REST : noms de champs |
| [Utini2000/Zendure-Solarflow-Local-HomeAssistant](https://github.com/Utini2000/Zendure-Solarflow-Local-HomeAssistant) | Changelog et configuration pour le 800 Pro |
| [reinhard-brandstaedter/solarflow](https://github.com/reinhard-brandstaedter/solarflow) | Script de commande : sens des champs de batterie |
| [frankherchet/zendure-mqtt-hacs-integration](https://github.com/frankherchet/zendure-mqtt-hacs-integration) | Intégration MQTT : noms de champs |
| [jknofe/zendure-mqtt-viewer](https://github.com/jknofe/zendure-mqtt-viewer) | Visionneuse MQTT : sens des champs |

Plusieurs de ces sources décrivent les mêmes noms de champs pour d'autres produits ou d'autres versions de firmware. Leur sens est transféré au nom de champ du cloud. Ce transfert est un risque. La section 11 indique où il entre en conflit.

### Limites

- Les mesures proviennent d'une seule installation et surtout d'une journée de décembre.
- Toutes les mesures sont en lecture seule. Rien n'a été écrit ni commandé.
- Aucune charge n'a été observée pendant les fenêtres de mesure antérieures, ni à partir de l'excédent PV, ni depuis le réseau. Une phase naturelle de charge ultérieure étaye l'interprétation de l'entrée CA (section 7) ; le sens de charge repose aussi sur une valeur de l'appli.
- Il n'y avait pas de soleil pendant les fenêtres, donc toutes les valeurs PV étaient nulles.
- Il y a eu un seul événement de décharge : environ 27 secondes de sortie à 800 W.
- Les relevés de l'appli ont été faits à la main. Leurs heures sont approximatives.

## 3. Légende des statuts

| Statut | Signification | Activé par défaut |
|---|---|---|
| `verified` (vérifié) | Comparé à la valeur affichée par l'appli, ou plusieurs mesures indépendantes concordent. | oui |
| `derived` (dérivé) | Découle de la structure des données ou d'un calcul cohérent. Aucune comparaison directe avec l'appli. | oui |
| `hypothesis` (hypothèse) | Non contrôlée, ou les éléments la contredisent. | non |

Une affirmation sans source dans ce document est marquée **unverified** (non vérifié).

## 4. Flux de la batterie

Deux champs du cloud décrivent le flux de puissance entre l'appareil et la batterie. Ici, nous les appelons flux A (`outputPackPower`) et flux B (`packInputPower`). La documentation officielle du cloud les nomme « output to pack power » et « pack input power ». Au sens littéral, le flux A est la puissance entrant dans le pack (charge) et le flux B la puissance sortant du pack (décharge). La documentation n'indique pas explicitement le sens.

| Grandeur | Champ | Statut | Fondement |
|---|---|---|---|
| Puissance de charge | `outputPackPower` (flux A) | `verified` (vérifié) | Un relevé de l'appli de 11 W pendant la charge (heure non notée). Un instantané du 2026-12-10 vers 12:07 indiquait aussi 11 W dans ce champ. Neuf autres projets concordent sur le sens. |
| Puissance de décharge | `packInputPower` (flux B) | `derived` (dérivé) | Sept autres projets concordent sur le sens. Le 2026-12-10 vers 15:23, un échantillon indiquait 799 W dans ce champ. Dans le même temps, la tension de la batterie est passée de 47,7 V à 46,0 V, et la puissance soutirée au réseau par le compteur a baissé d'environ 1,4 kW. Aucune comparaison avec l'appli. |
| Puissance nette de la batterie | `outputPackPower` moins `packInputPower` | `hypothesis` (hypothèse) | Positive en charge. Le signe n'est pas confirmé. Une autre intégration utilise le signe inverse (section 11). |

> **Avertissement.** Le sens de décharge n'est pas confirmé par l'appli. Dans la même minute, l'état de charge est passé de 10 % à 11 %. La décharge n'a déplacé qu'environ 5,7 Wh, trop peu pour apparaître par paliers de 1 %. Les données ne confirment ni n'infirment le sens sur ce point. Le flux A indiquait 0 W pendant la décharge, ce que prédit la lecture de charge.

### Déclarations antérieures

Les versions antérieures de l'intégration ont indiqué à plusieurs reprises le sens de la batterie. Les modifications sont consignées dans [CHANGELOG.md](../CHANGELOG.fr.md).

| Version | Déclaration | Résultat |
|---|---|---|
| 0.3.0b2 | Flux inversés : `outputPackPower` en charge, `packInputPower` en décharge | Énoncé sans comparaison avec l'appli. |
| 0.3.0b3 | Inversion retirée. Sens « non validé ». Les deux flux nommés de façon neutre (flux A, flux B). | La déclaration antérieure a été retirée. |
| 0.5.0 | `outputPackPower` en charge : `verified` (vérifié) ; `packInputPower` en décharge : `derived` (dérivé) | Statut actuel, comme dans le tableau ci-dessus. |

Le changelog de 0.3.0b2 indiquait « flux A = charge » sans comparaison avec l'appli. La version 0.3.0b3 a retiré cette déclaration. La version 0.5.0 a rétabli le sens de charge sur la base d'une valeur de l'appli et de sources externes. Le sens de décharge reste plus faiblement étayé. Les anciennes entrées du changelog ne sont pas réécrites.

## 5. Totaux journaliers et comparaison avec l'appli

L'appli affiche des totaux journaliers pour l'entrée et la sortie de la batterie, l'entrée et la sortie de la maison, ainsi que d'autres valeurs. Le cloud dispose de `todayEnergy` (en Wh) et d'un ensemble de champs `...Cycle`.

**Relevés de l'appli (notés à la main, non exportés) :**

| Relevé | Date et heure | Entrée batterie (Wh) | Sortie batterie (Wh) | Input PC, libellé de l'appli (Wh) | Sortie vers la maison (Wh) | Prise hors réseau (Wh) | Entrée réseau et PV de toiture (Wh) |
|---|---|---|---|---|---|---|---|
| A | antérieur, préliminaire ; heure non notée | 239 | 77 | - | - | - | - |
| B | 2026-12-10, vers 16:30 | 249,09 | 144,35 | 0,57 | 140,35 | 179,51 | 413,96 |

**Valeurs du cloud au moment du relevé B** (un instantané à 16:29:42) : `todayEnergy` 0,57 Wh, tous les champs `...Cycle` à 0, flux de batterie à 0 W.

- `todayEnergy` correspond à la valeur « Input PC » de l'appli du relevé B (0,57 Wh). C'est une seule valeur concordante. Pendant la fenêtre de mesure de 10 minutes, qui comprenait la décharge d'environ 5,7 Wh, `todayEnergy` est resté à 0,57 Wh. Il ne suit donc pas le flux de la batterie. Il ne suit peut-être qu'une seule entrée. Statut : `hypothesis` (hypothèse).
- Les champs `...Cycle` étaient à 0 alors que l'appli affichait des totaux journaliers positifs. Cela plaide contre le fait qu'il s'agisse des totaux journaliers. C'est un seul instantané, donc non concluant. Statut : `hypothesis` (hypothèse).
- Jusqu'ici, aucun champ du cloud ne reproduit les totaux journaliers de l'appli. L'intégration n'utilise donc pas les champs de cycle comme totaux.

**Enregistrement continu :** un enregistrement des champs du cloud à intervalles d'une minute a été lancé le 2026-12-10 à 16:30. Au moment de la rédaction de cette page, il n'avait pas tourné pendant 60 minutes ; il n'a donc pas encore été évalué.

## 6. Entrées PV

Une prise connectée de mesure serait raccordée au connecteur Schuko du SolarFlow, selon l'utilisateur. Le sens du raccordement physique et un éventuel fonctionnement hors réseau ne sont pas établis.

| Champ | Nommé dans la documentation du cloud | Intégration | Statut | Fondement |
|---|---|---|---|---|
| `pvNum` | non | nombre d'entrées PV | `derived` (dérivé) | 4 dans chaque relevé. Aucune autre source ne nomme la clé. |
| `solarInputPower` | oui, « solar input power » (total) | puissance PV totale | `verified` (vérifié) | Une comparaison approximative : appli 266 W, entité HA directe 270 W le 2026-12-11 vers 09 h 15 ; recorder à 09 h 15 min 10 s. Section 17. |
| `solarPower1`, `solarPower2` | oui, « Solar1 / Solar2 input power » | non associés, listés comme incertains | `hypothesis` (hypothèse) | Nommés dans la documentation du cloud. Nuls dans tous les relevés. |
| `pvPower1`, `pvPower3` | non | une entité par entrée | `verified` (vérifié) | Une comparaison avec l'appli le 2026-12-11 à 09 h 12 (section 17). |
| `pvPower2`, `pvPower4` | non | une entité par entrée | `verified` (vérifié) à 0 W | Nommés par un seul autre projet. Aucune source ne les relie à `solarPower1` à `solarPower4`. Comparés à l'appli à 0 W seulement, un relevé le 2026-12-11 (section 17). Pas encore comparés à une valeur non nulle. |
| `solarPower3`, `solarPower4` | non | non associés | `hypothesis` (hypothèse) | Nommés dans les listes de propriétés d'autres projets. |

> **Avertissement.** L'intégration associe `pvPower1` à `pvPower4`, dont les noms proviennent d'un seul autre projet. La documentation du cloud nomme à la place `solarPower1` et `solarPower2`, qui ne sont pas associés. La comparaison avec l'appli a porté sur `pvPower1` et `pvPower3` lors d'un relevé, et sur `pvPower2` et `pvPower4` à 0 W seulement. D'autres comparaisons à des valeurs non nulles restent nécessaires, notamment pour PV2 et PV4. La comparaison de la puissance totale ne prouve pas l'égalité avec les canaux.

Dans un ancien instantané, `solarInputPower` indiquait 11 W alors que les quatre champs `pvPower` indiquaient 0 ; cela reste inexpliqué (section 11). Le 2026-12-11, la puissance totale a été comparée séparément et directement à l'appli, et PV1 et PV3 en plein jour. PV2 et PV4 ne correspondaient qu'à 0 W (section 17).

## 7. Réseau, prise hors réseau et sortie vers la maison

| Champ | Signification | Statut | Fondement |
|---|---|---|---|
| `outputHomePower` | sortie vers la maison, pas consommation totale ni puissance de la batterie seule | `verified` (vérifié) | Une comparaison approximative le 2026-12-11 vers 09 h 15 : appli 202 W et entité HA directe 203 W. Cela ne confirme pas le sens du soutirage ou de l'injection réseau. Un ancien échantillon à 799 W à 15:23:39 suivait de 25 s une sortie en direct de 800 W. |
| `outputLimit`, `inverseMaxPower` | limite de sortie et puissance maximale de l'onduleur | `derived` (dérivé) | Même sens dans la documentation du cloud et dans d'autres projets. Toutes deux à 800 W, correspondant à la limite de décharge (section 9). |
| `gridInputPower` (`sf_grid_input_w`) | entrée CA du SolarFlow, pas injection réseau ni soutirage total du foyer | `derived` (dérivé) | Une phase naturelle de charge le 2026-12-11 vers 16 h 38 min 20 s : 1000 W ; prise de mesure environ 999,7 W, charge batterie 1000 W, sortie vers la maison et hors réseau à 0 W chacune, puissance D0 passée d'environ 158 à 1179 W. L'utilisateur confirme que la prise mesure le branchement Schuko du SolarFlow. Elle affiche une puissance positive dans les deux sens. Pas de comparaison avec l'appli ni de validation des autres modes. Activée par défaut pour les nouvelles installations ; les entrées existantes du registre conservent leur réglage. |
| `gridOffPower` | sortie à la prise hors réseau | `derived` (dérivé) | Confirmation de l'utilisateur : l'appareil a une seule prise hors réseau. Total journalier de l'appli : 179,51 Wh le 2026-12-10. L'entité affiche une puissance ; la valeur de l'appli est une énergie journalière totale, donc une comparaison de puissance reste ouverte. |
| `gridOffPower2` | deuxième sortie hors réseau | absent de cet appareil | L'appareil n'a qu'une seule prise hors réseau (confirmation de l'utilisateur). Le champ est toujours à 0. Non associé. |
| `acOutputPower`, `dcOutputPower` | sortie AC et DC | `hypothesis` (hypothèse) | La documentation du cloud les mentionne pour d'autres modèles. Nul dans tous les relevés. |
| `invOutputPower` | sortie de l'onduleur | `hypothesis` (hypothèse) | Un seul autre projet. Affectation incertaine. |
| `chargeAvailPower`, `dischargeAvailPower` | puissances de charge et de décharge disponibles | `hypothesis` (hypothèse) | N'apparaît que dans les données de test d'un autre projet. Non comparé. |

**Intégrale du compteur (smart meter) (2026-12-10, 15:14 à 15:25).** Onze échantillons de la puissance totale du compteur, pris à une minute d'intervalle et intégrés selon la règle des trapèzes, donnent 2255 Wh. Le compteur d'énergie du smart meter a augmenté de 2141 Wh sur les mêmes 603 secondes. L'écart est de -5 %. L'échantillonnage à une minute est grossier pour la variation de 1,4 kW pendant la décharge, ce qui peut expliquer une partie de l'écart. Statut : `derived` (dérivé).

## 8. Autres champs

| Champ | Signification | Statut | Fondement et remarques |
|---|---|---|---|
| `electricLevel` | état de charge | `derived` (dérivé) | État de charge de la batterie en pourcentage. La documentation du cloud et d'autres projets concordent sur le sens. Cohérent avec la tension des mesures. Aucune comparaison avec l'appli documentée (section 11). |
| `socSet` | état de charge cible | `derived` (dérivé) | Valeur brute par paliers de 0,1 % (1000 = 100 %), constante dans tous les relevés. Quatre autres projets utilisent la même échelle. |
| `minSoc` | état de charge minimal | `derived` (dérivé) | Valeur brute par paliers de 0,1 % (100 = 10 %), constante. L'événement de décharge s'est déroulé entre 10 % et 11 %, donc la valeur ne l'a pas arrêté. Le fait qu'il s'agisse d'une limite stricte n'a pas été testé. |
| `totalVol` | tension de la batterie | `derived` (dérivé) | Paliers de 0,01 V (documentation du cloud et trois autres projets). 47,70 V dans l'instantané, 46,0 V au point le plus bas de l'événement de décharge, 47,5 V après la remontée. |
| `pack.maxTemp` | température de la batterie | `derived` (dérivé) | Unité plausible d'après la formule locale avec décalage. Pas confirmée par l'appli (voir ci-dessous). |
| `remainOutTime` | temps de sortie restant | `hypothesis` (hypothèse) | D'autres projets indiquent des minutes. Non vérifié par rapport au cloud ni à l'appli. 59940 est une valeur de substitution pour « pas d'estimation ». Valeurs observées dans la fenêtre : 16, 35, 645, 1290 et 59940, changeant sans raison visible. |
| `todayEnergy` | énergie du jour (Wh) | `hypothesis` (hypothèse) | Voir la section 5. |
| `chargePower` (en direct) | puissance de charge en direct | `hypothesis` (hypothèse) | Un pic de 1084 W pendant 3 s sans changement dans les champs de batterie. Intégrale de 0,90 Wh sur 10 minutes. Non identifié. |
| `outputPower` (en direct) | puissance de sortie en direct | `hypothesis` (hypothèse) | Un événement de 800 W pendant environ 27 s, correspondant à la sortie vers la maison. Intégrale de 5,66 Wh. Maintenu comme hypothèse (section 12). |
| `packState` | code d'état de la batterie | `hypothesis` (hypothèse) | Documentation du cloud : 0 veille, 1 entrée, 2 sortie. Les observations ne confirment pas 1 comme sens unique (1 apparaît aussi au repos), voir la section 13. Pour 2, cohérent avec la section 4. Non comparé à l'appli. |
| `gridState` | état de la connexion au réseau | `hypothesis` (hypothèse) | Nommé comme état de connexion. La correspondance 1 = « connecté » n'est qu'indirecte. |
| `faultLevel` | gravité du défaut | `hypothesis` (hypothèse) | Une seule source le nomme. Niveaux inconnus. Nul dans tous les relevés. |
| `mode`, `chargeMode`, `LCNState` | non associés | `hypothesis` (hypothèse) | Observés dans les messages MQTT, pas dans le fixture de test. Constants dans la fenêtre (0, 0, 1). Signification inconnue. |
| `acMode` | non associé (configuration) | `hypothesis` (hypothèse) | Constant à 2 dans la fenêtre. Signification inconnue. |
| `hyperTmp` | non associé | `hypothesis` (hypothèse) | D'autres projets lisent une température par paliers de 0,1 K. La documentation du cloud ne mentionne pas ce champ. |
| `batcur` | non associé | `hypothesis` (hypothèse) | Aucune source ne définit le signe. Une fois le signe connu, il pourrait servir de contrôle indépendant du sens des flux. |

### Température du pack

Trois lectures de la même valeur brute circulent :

| Source | Formule | La valeur brute 284,1 devient |
|---|---|---|
| Documentation officielle du cloud | valeur en kelvins | 10,95 °C |
| Autres projets (huit références) | (valeur - 2731) / 10 °C, unité brute 0,1 K | -244,7 °C |
| L'intégration | valeur / 10 °C, sans décalage | 28,41 °C |

Le test de l'intégration utilise 284,1 et attend 28,41 °C. Les sources ne tranchent pas quelle lecture est correcte. Le cloud envoie des décimales (284,1), alors que les autres projets utilisent des entiers, ce qui rend le transfert discutable.

> **Avertissement.** Ne lisez pas la température du pack en °C tant qu'elle n'a pas été comparée à l'appli à une température connue. L'intégration la marque `hypothesis` (hypothèse) depuis 0.5.0. Cette page n'étaye pas ce statut pour l'unité (section 11).

## 9. Réglages : appli et cloud

Le 2026-12-10 vers 16:31, les réglages affichés dans l'appli ont été comparés à la main aux valeurs du cloud. Les réglages ont seulement été lus, pas modifiés.

| Réglage de l'appli | Champ du cloud | Valeur du cloud | Résultat |
|---|---|---|---|
| Limite maximale de décharge, 800 W | `dischargeLimit` | 800 | correspond : `verified` (vérifié) |
| Limite maximale de charge, 1200 W | `chargeLimit` | 1200 | correspond : `verified` (vérifié) |
| Courant maximal, 63 A | `currentLimit` | 63 | correspond : `verified` (vérifié) |
| Tarif fixe, 0,30 € par kWh | `fixPrice` | 0,3 | correspond : `verified` (vérifié) |
| Export de l'énergie excédentaire : désactivé | `energyExport`, `exportLimit` | 2 et 0 | probablement désactivé : `derived` (dérivé). Non commuté. |

- Depuis le 2026-12-31, l'intégration en lecture seule expose `chargeLimit`, `dischargeLimit` et `currentLimit` comme capteurs sur un appareil HEMS séparé ; elle ne modifie toujours pas ces réglages.
- Sur l'appareil, `outputLimit` et `inverseMaxPower` sont tous deux à 800 W, correspondant à la limite de décharge.
- **Avertissement :** le `inputLimit` de l'appareil est à 0. Ce n'est pas la limite de charge. La limite de charge est `chargeLimit`.

## 10. Nom du modèle

L'intégration nomme l'appareil **SolarFlow 800 Pro2**. Ce nom est une constante fixe. Le nom de l'appareil affiché dans Home Assistant provient du cloud. La charge utile de test ne contient pas de champ modèle, donc le modèle n'est confirmé par aucun champ. Un autre projet nomme son appareil « SolarFlow 800 Pro » (sans le 2) et indique n'avoir testé que ce modèle. Statut : `derived` (dérivé) à partir du nom de l'appareil.

## 11. Contradictions et traitement

| N° | Sujet | Ce que disent les sources | Traitement |
|---|---|---|---|
| 1 | Historique du sens de la batterie | 0.3.0b2 a inversé les flux. 0.3.0b3 a retiré cela. 0.5.0 a rétabli le sens de charge. | Résolu comme à la section 4. Le sens de décharge reste `derived` (dérivé). |
| 2 | Inversion « vérifiée » alléguée | Un autre projet affirme que les deux champs de batterie sont inversés sur ce modèle et qu'il l'a vérifié. Ses propres commentaires de configuration utilisent les noms officiels. | Non retenue comme preuve. Si l'inversion était réelle, le sens de la section 4 serait faux. Une comparaison avec l'appli tranche. |
| 3 | Signe de la valeur nette | Une autre intégration utilise le positif pour la décharge. Cette intégration utilise le positif pour la charge. | Cette page utilise le signe de l'intégration. Vérifier le signe avant de comparer des valeurs. |
| 4 | Unité de la température du pack | Trois lectures (section 8). | Ouvert. Une comparaison avec l'appli est nécessaire. |
| 5 | Statut des champs d'état de charge | L'intégration et le catalogue d'entités qualifient `electricLevel`, `minSoc` et `socSet` de `verified` (vérifié) par rapport à l'appli. Aucune comparaison de ces champs avec l'appli n'est documentée. | Résolu en 0.5.0 : l'intégration les classe désormais `derived` (dérivé), comme cette page. |
| 6 | Noms des champs PV | La documentation du cloud nomme `solarPower1` et `solarPower2`. L'intégration associe `pvPower1` à `pvPower4` (un autre projet) et classe `solarPower1` et `solarPower2` comme incertains. | Partiellement résolu pour `pvPower1` et `pvPower3` par la comparaison du 2026-12-11 (section 17, un relevé chacun). `pvPower2` et `pvPower4` à 0 W seulement. Ouvert : valeurs non nulles pour les quatre entrées, et association de `solarPower1` et `solarPower2`. |
| 7 | Statut des valeurs du compteur | L'intégration classe les valeurs du compteur comme `verified` (vérifié). Cette page dispose d'un contrôle par intégrale (-5 %), mais aucune comparaison documentée des valeurs du compteur avec l'appli. | Résolu en 0.5.0 : l'intégration classe désormais les valeurs du compteur comme `derived` (dérivé), comme le suggère le contrôle par intégrale. |
| 8 | Énergie du jour | Les versions antérieures la classaient `verified` (vérifié). Corrigé en 0.5.0. La clé d'entité contient « kWh », mais l'unité est le Wh. | `hypothesis` (hypothèse). Les clés ne sont pas renommées, car cela changerait les identifiants d'entités. |
| 9 | Flux A pendant la décharge | Le flux A indiquait 0 W pendant l'événement de décharge. | Pas une contradiction. La lecture de charge prédit 0 W pendant une décharge. |
| 10 | Valeur de charge unique | Le relevé de 11 W s'accompagnait d'une chute de tension de 0,10 V dans le même instantané. L'heure du relevé de l'appli n'est pas notée. | Maintenu `verified` (vérifié) selon la règle (une comparaison avec l'appli). Faible tant que davantage de données de charge n'existent pas. |
| 11 | PV dans un instantané | `solarInputPower` indiquait 11 W alors que tous les champs `pvPower` indiquaient 0. | Non résolu. |
| 12 | État de charge pendant la décharge | L'état de charge a augmenté d'un palier dans la minute de l'événement. | Ouvert. Un palier est plus grossier que l'énergie de l'événement (section 4). |

## 12. Points ouverts

Les tests qui modifient le fonctionnement de l'appareil sont réalisés par le propriétaire de l'installation et nécessitent son accord explicite. Tout le reste est en lecture seule.

| Point | Condition du test | Statut |
|---|---|---|
| Sens et valeur de charge | Charger à partir de l'excédent PV ou du réseau. Relever la valeur de charge de l'appli au début et à la fin. Noter `outputPackPower`, `electricLevel` et `todayEnergy`. | Une phase naturelle de charge CA observée (section 7) ; la comparaison prévue avec l'appli et la charge sur surplus PV restent ouvertes. |
| Décharge avec une charge connue | Allumer un consommateur connu, de puissance connue, pendant que la batterie l'alimente. Relever l'appli et le cloud en même temps. | Un seul événement. |
| Signe de la valeur nette de batterie | Découle des deux tests ci-dessus. | Ouvert. |
| Entrées PV | Plein jour. Relever `solarInputPower`, `pvPower1` à `pvPower4`, `solarPower1` et `solarPower2`, ainsi que la valeur de l'appli pour chaque entrée au même moment. | `pvPower1` et `pvPower3` comparés une fois le 2026-12-11 (section 17). `pvPower2` et `pvPower4` comparés à 0 W seulement. Ouvert. |
| PV2 et PV4 à des valeurs non nulles | Plein jour. Relever la valeur de l'appli et celle de l'intégration pour `pvPower2` et `pvPower4` au même moment, à une valeur supérieure à 0 W. | Pas encore comparé. |
| Unité de la température du pack | Deux relevés à des températures connues, comparés à l'appli. | Ouvert. |
| Énergie du jour | Reproduire le bilan journalier de l'appli en Wh sur une fenêtre définie. Vérifier si `todayEnergy` suit une entrée. | Non reproduit. |
| Temps de sortie restant | Comparer à l'affichage de l'appli pendant une décharge. Confirmer l'unité. | Ouvert. |
| Prise hors réseau | Charge hors réseau de puissance connue. | Confirmé par l'utilisateur ; l'appareil a une seule prise. |
| Valeurs en direct `outputPower` et `chargePower` | Comparer à l'appli lors des événements de charge et de décharge. | `hypothesis` (hypothèses). |
| Interrupteur d'export | Ne fait pas partie de ces tests. Uniquement avec l'accord explicite du propriétaire. | Non commuté. |
| Enregistrement continu | Évaluer après au moins 60 minutes : variations par champ et leurs heures, uniquement agrégées. | En cours. Pas encore évalué. |

## 13. Codes d'état

`packState` (batterie), `gridState` (connexion au réseau) et `faultLevel` (gravité du défaut) sont des hypothèses. Elles sont créées désactivées, dans la catégorie de diagnostic.

| Champ et code | Observation | Verdict |
|---|---|---|
| `packState` 0 | Non observé. | Ouvert. Signification non établie. La documentation du cloud le nomme « veille ». |
| `packState` 1 | Observé pendant la charge et au repos. | La documentation le nomme « entrée ». Un seul sens ne correspond pas aux deux cas : 1 n'est donc pas lu comme « charge ». |
| `packState` 2 | Correspond de façon fiable à la décharge dans les observations. | Cohérent avec le sens de décharge de la section 4. Non comparé à l'appli : le statut reste `hypothesis` (hypothèse). |
| `gridState`, `faultLevel` | Aucune nouvelle observation dans cette version. | Inchangés, voir la section 8. |

La valeur est affichée telle quelle, sous forme de nombre. Une étiquette textuelle serait une interprétation que les données ne soutiennent pas encore.

## 14. Intervalles d'interrogation

L'intervalle d'interrogation du cloud a été réglé sur 10, 30 et 60 secondes. Chaque réglage a duré 5 minutes, et toutes les réponses étaient réussies.

| Intervalle | Requêtes en 5 minutes | Statut HTTP | Temps de réponse médian |
|---|---|---|---|
| 10 s | 30 | 200 dans tous les cas | 203 ms |
| 30 s | 10 | 200 dans tous les cas | 140 ms |
| 60 s | 5 | 200 dans tous les cas | 145 ms |

- Aucune limitation de débit observée.
- Le test montre que le cloud répond aux trois intervalles. Il ne montre pas que les valeurs sont plus fraîches avec des intervalles plus courts. **La fraîcheur n'est pas établie.** La fréquence de mise à jour du cloud n'est pas connue à partir de ce test.
- Source : notes de test du mainteneur. Les données brutes ne sont pas dans le dépôt, et la date du test n'est pas consignée. Traiter les chiffres comme préliminaires tant que les données agrégées ne sont pas publiées.

## 15. Totaux d'énergie

- `sf_pack_charge_total_kwh` et `sf_pack_discharge_total_kwh` sont intégrés à partir de la puissance de la batterie : charge à partir du flux A (`outputPackPower`), décharge à partir du flux B (`packInputPower`). L'intégration utilise la règle des trapèzes entre deux interrogations consécutives. Un écart de plus de 180 secondes n'est pas intégré, car la puissance pendant cet intervalle est inconnue.
- `sf_pv_total_kwh` est la somme des quatre entrées PV (champs `pvPower1` à `pvPower4`, exposés sous `sf_pv1_power_w` à `sf_pv4_power_w`), intégrée sur l'intervalle d'interrogation. Elle n'utilise pas `solarInputPower`. Statut `derived` ; activée par défaut. Les entrées 2 et 4 ne sont pas encore comparées à une valeur non nulle.
- Le cloud ne fournit pas de compteur d'énergie pour la batterie ni pour le PV. Les totaux sont donc des estimations, et l'erreur d'échantillonnage de l'intervalle d'interrogation demeure.
- Le contrôle du compteur (section 7) donne -5 % pour une intégration du même type sur 603 secondes avec des échantillons d'une minute. Les totaux de batterie n'ont pas de comparaison avec l'appli ni avec un compteur ; leur erreur n'est donc pas mesurée.
- Statut : totaux d'énergie calculés de la batterie et énergie PV totale `derived` (dérivés). Pour l'énergie PV, la comparaison avec les totaux journaliers de l'application et les valeurs non nulles des entrées 2 et 4 restent ouvertes.

## 16. Reproductibilité

**Dans le dépôt.** `custom_components/zendure_cloud/client/mapping.py` contient l'association et le statut de chaque champ. `tests/test_mapping.py` échoue lorsqu'un champ du cloud n'est ni associé ni listé avec une raison. `tests/fixtures/snapshot.json` est une charge utile de test. [entity-catalog.fr.md](entity-catalog.fr.md) indique quel champ devient quelle entité, et pourquoi les autres ne le font pas.

**Hors du dépôt.** Les scripts d'enregistrement et d'évaluation ne sont pas publiés, car ils nécessitent le compte. Ils font trois choses : prélever le détail du cloud une fois par minute et enregistrer l'heure et les valeurs, enregistrer les messages d'énergie MQTT avec leurs horodatages, et calculer les variations par champ ainsi que les intégrales. Les étapes ci-dessous décrivent la méthode afin qu'elle puisse être reproduite.

**Étapes.**

1. Lecture seule. Aucune requête d'écriture. N'utiliser que la requête de détail et l'abonnement MQTT passif.
2. Prélever le détail de l'appareil une fois par minute, au même rythme que l'intégration. Enregistrer l'horodatage et les champs des sections 4, 6, 7 et 8.
3. Enregistrer les messages d'énergie MQTT avec leurs horodatages. Dans la fenêtre du 2026-12-10, il y en avait environ sept par minute.
4. Noter les valeurs de l'appli au début et à la fin d'une fenêtre, avec la date, l'heure et les libellés de l'appli. Ne pas enregistrer de noms de compte.
5. Évaluer : variations par champ et leurs heures. Intégrales de puissance (règle des trapèzes pour les échantillons, maintien de la dernière valeur pour les messages MQTT). Comparer les totaux d'énergie avec le compteur d'énergie du smart meter.
6. Ne publier que des résultats agrégés. Pas de dumps bruts contenant des identifiants.

**Limites.** Un échantillon d'une minute ne peut pas dater des événements plus courts qu'une minute. La datation des événements courts ne provient que des messages MQTT.

## 17. Vérification par rapport à l'appli

Le 2026-12-11, les valeurs affichées dans l'appli ont été relevées à la main et comparées aux valeurs de l'intégration. Chaque ligne indique l'heure du relevé, la valeur de l'appli, la valeur de l'intégration et l'écart (intégration moins appli). Le statut est celui que l'intégration attribue au champ.

| Champ | Heure du relevé | Appli | Intégration | Écart | Statut |
|---|---|---|---|---|---|
| Puissance PV1 (`pvPower1`) | 2026-12-11, 09 h 12 | 110 W | 111 W | +1 W | `verified` (vérifié) |
| Puissance PV3 (`pvPower3`) | 2026-12-11, 09 h 12 | 125 W | 126 W | +1 W | `verified` (vérifié) |
| Puissance PV2 (`pvPower2`) | 2026-12-11, heure non notée | 0 W | 0 W | 0 W | `derived` (dérivé) |
| Puissance PV4 (`pvPower4`) | 2026-12-11, heure non notée | 0 W | 0 W | 0 W | `derived` (dérivé) |
| Puissance PV1 (`pvPower1`) | 2026-12-11, 09 h 15 | non relevée | 136 W | non comparée | voir 09 h 12 |
| Puissance PV3 (`pvPower3`) | 2026-12-11, 09 h 15 | non relevée | 134 W | non comparée | voir 09 h 12 |
| Puissance PV totale (`solarInputPower`, `sf_pv_power_w`) | 2026-12-11, vers 09 h 15 | 266 W | 270 W (entité HA directe ; recorder à 09 h 15 min 10 s) | +4 W | `verified` (vérifié) |
| Puissance de charge de la batterie (`outputPackPower`) | 2026-12-11, 09 h 15 | 64 W | 67 W | +3 W | `verified` (vérifié) |
| Sortie vers la maison (`outputHomePower`, `sf_home_power_w`) | 2026-12-11, vers 09 h 15 | 202 W | 203 W (entité HA directe) | +1 W | `verified` (vérifié) |
| Soutirage réseau du jour, somme des circuits du compteur (`meter_energy_today_kwh`) | 2026-12-11, 09 h 21 | 29,03 kWh | 29,03 kWh | 0 kWh | `derived` (dérivé) |
| Entrée PC, énergie du jour (`todayEnergy`) | 2026-12-10, 16 h 30 | 0,57 Wh | 0,57 Wh | 0 Wh | `hypothesis` (hypothèse) |

**Remarques sur le tableau.**

- Les valeurs de l'appli ont été relevées à la main, à des moments légèrement différents. Les heures sont approximatives.
- PV2 et PV4 : l'appli et l'intégration indiquaient chacune 0 W (relevé du 2026-12-11, heure non notée). La comparaison ne porte que sur 0 W. Une comparaison à une valeur non nulle reste à faire.
- Vers 09 h 15, l'entité HA directe de puissance totale issue de `solarInputPower` indiquait séparément 270 W, enregistré à 09 h 15 min 10 s, contre 266 W dans l'appli à un moment approximativement simultané. PV1 et PV3 indiquaient aussi 136 W et 134 W, soit 270 W ; cette somme ne fonde pas la comparaison du champ direct et ne prouve pas l'égalité avec les canaux. Leurs valeurs dans l'appli à 09 h 15 n'ont pas été relevées ; la comparaison par canal repose sur 09 h 12.
- L'appli indique une injection réseau de 2,8 kWh. Le compteur d'injection du smart meter (`meter_export_today_kwh`) indique 0 kWh. Les deux ne correspondent pas. Ouvert.
- L'appli indique en outre un total journalier de 29,18 kWh de soutirage réseau ; il n'a pas été comparé directement.

**Méthode.** Une valeur instantanée est comparée à une valeur de l'appli relevée à un moment approximativement simultané. Les totaux journaliers sont intégrés à partir des statistiques (moyennes horaires) depuis 0 h, une fois les heures closes. La comparaison des totaux journaliers reste à faire.

**Points explicitement ouverts.** PV2 et PV4 à des valeurs non nulles : pas encore comparés. Énergies solaires journalières, énergie chargée et déchargée de la batterie, sortie vers la maison et prise hors réseau. Les valeurs de l'appli pour la prise hors réseau sont 60,05 Wh, 29,93 Wh, 16,5 Wh, 32,89 Wh et 115,17 Wh. Aucune n'a été comparée à l'intégration.

**Limites.** Un relevé par champ n'est pas un test de stabilité. La vérification PV repose sur un relevé par champ. PV2 et PV4 n'ont été comparés qu'à 0 W.
