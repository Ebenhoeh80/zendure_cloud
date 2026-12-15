# Catalogue des entités : SolarFlow 800 Pro2

> English primary version: [entity-catalog.md](entity-catalog.md) · Deutsche Fassung: [entity-catalog.de.md](entity-catalog.de.md) · Version française: this page · Versión en español: [entity-catalog.es.md](entity-catalog.es.md)

Cette page explique quels champs du cloud Zendure pour le SolarFlow 800 Pro2 deviennent des entités, et pourquoi les autres ne le deviennent pas. La correspondance faisant foi se trouve dans `custom_components/zendure_cloud/client/mapping.py`. Un test (`tests/test_mapping.py`, classe `FieldCoverageTest`) échoue si un nouveau champ du cloud apparaît sans être associé ni listé avec une raison. Les valeurs en direct du broker MQTT ont leur propre section ci-dessous.

## Valeurs de statut

| Statut | Signification | Activée par défaut |
|---|---|---|
| `verified` (vérifié) | Comparé à la valeur affichée dans l'appli Zendure | oui |
| `derived` (dérivé) | Découle de la structure de la réponse ou d'une mesure cohérente | oui |
| `hypothesis` (hypothèse) | Plausible d'après le nom du champ ou l'étiquette, non validé | non |

Les noms d'entités ne portent pas de marqueur « non vérifié ». Le statut d'évidence reste visible dans l'attribut `evidence_status` ; les noms ne sont que des noms d'affichage et les clés d'entité ainsi que les identifiants uniques ne changent pas.

## Entrées PV

Le cloud signale quatre entrées PV (`pvNum` = 4) avec les champs `pvPower1` à `pvPower4`, et le total `solarInputPower`. Toutes sont des entités. Le 2026-12-11, PV1 (`sf_pv1_power_w`) et PV3 (`sf_pv3_power_w`) correspondaient à l'affichage de l'appli sur un relevé (`verified`). PV2 (`sf_pv2_power_w`) et PV4 (`sf_pv4_power_w`) correspondaient à 0 W sur un relevé de l'appli le 2026-12-11 (heure non notée) ; elles sont `derived` (identité de champ, pas encore comparées à une valeur non nulle). La puissance PV totale `solarInputPower` (`sf_pv_power_w`) est `verified` sur la base d'une comparaison approximativement simultanée le 2026-12-11 vers 09 h 15 : appli 266 W, entité Home Assistant directe 270 W (recorder à 09 h 15 min 10 s). Elle est activée par défaut pour les nouvelles installations ; les entrées existantes du registre conservent leur réglage. Elle n'est pas utilisée pour l'énergie PV totale, qui intègre PV1–PV4. Détails : [FINDINGS.fr.md](FINDINGS.fr.md), section 17.

## Batterie

- État de charge et limites : `electricLevel`, `minSoc`, `socSet` (`derived` (dérivé) : cohérents avec la tension de la batterie et les limites ; pas encore comparés à l'appli).
- Température : `maxTemp` du pack de batterie (`derived` (dérivé) : l'unité est plausible d'après la formule locale avec décalage, mais elle n'est pas confirmée par l'appli).
- Tension : `totalVol` du pack en 0,01 V (`derived` (dérivé) ; cohérent avec les tensions de cellules `maxVol` et `minVol`, qui sont aussi en 0,01 V).
- Charge et décharge : le flux A (`outputPackPower`) correspond à la puissance de charge et le flux B (`packInputPower`) à la puissance de décharge. D'autres projets externes concordent sur ce sens ; la documentation du cloud nomme les champs sans indiquer de sens. L'appli affichait 11 W en charge, ce qui correspond au flux A. Le seul événement de décharge mesuré correspondait au flux B (799 W avec chute de tension), mais l'état de charge a augmenté dans la même minute et le flux A indiquait 0 W à ce moment-là. Le sens de décharge est donc étayé, mais **pas encore entièrement confirmé**.
- `sf_battery_power_w` est le flux A moins le flux B : positif en charge, négatif en décharge. C'est le signe inverse de la valeur de batterie dans l'intégration Home Assistant de Zendure.
- Entités par pack : si `packDataList` contient un pack, l'intégration crée `sf_pack1_*`, `sf_pack2_*`, etc. pour les packs 1 à 8. SOC, puissance, courant, état et état de chauffage sont disponibles. Les numéros de série des packs ne sont jamais utilisés comme ID ou nom d'entité.
- Mesures par pack : pour chaque pack rapporté 1–8, l'intégration associe SOC, puissance, courant, état et état de chauffage à `sf_pack<n>_<soc_percent|power_w|current_a|state|heat_state>`. Les numéros de série des packs ne sont jamais exposés.
- Firmware : la chaîne de version `version` du pack (`derived` (dérivé)).

## Sortie, réseau et limites

`outputHomePower` (`sf_home_power_w`, « sortie vers la maison ») est `verified` (vérifié) par une comparaison approximativement simultanée le 2026-12-11 vers 09 h 15 : appli 202 W et entité Home Assistant directe 203 W. C'est la sortie vers la maison, pas la consommation totale ni la puissance de la batterie seule ; cela ne confirme pas le sens du soutirage ou de l'injection réseau. Un événement antérieur affichait 799 W, correspondant à la sortie MQTT. La prise hors réseau `gridOffPower` (entité « Off-grid outlet ») est `derived` (dérivée) : l'appareil dispose d'une seule prise hors réseau et une énergie journalière de l'appli existe, mais aucun relevé de puissance n'a été comparé. `gridOffPower2` n'est pas présent sur cet appareil et n'est pas associé. `gridInputPower` (`sf_grid_input_w`) est `derived` (dérivé) : une phase naturelle de charge le 2026-12-11 vers 16 h 38 min 20 s affichait 1000 W contre environ 999,7 W à une prise de mesure. C'est l'entrée CA du SolarFlow, pas l'injection réseau ni le soutirage total du foyer ; la prise affiche des valeurs positives dans les deux sens. Pas de comparaison avec l'appli ni de validation des autres modes. Activée par défaut pour les nouvelles installations ; les entrées existantes du registre conservent leur réglage. Les autres champs de sortie (`acOutputPower`, `dcOutputPower`, `invOutputPower`) ainsi que les puissances disponibles (`chargeAvailPower`, `dischargeAvailPower`) sont `hypothesis` (hypothèses). `outputLimit` et `inverseMaxPower` sont `derived` (dérivés).

## Énergie et temps

- `todayEnergy` : énergie du jour en Wh ; `hypothesis` (hypothèse), non vérifié. La valeur est restée à 0,57 Wh pendant une décharge de 10 minutes et ne correspond pas au bilan journalier de l'appli (239 Wh en entrée, 77 Wh en sortie). L'entité est désactivée par défaut. Les versions antérieures de cette page le listaient comme `verified` (vérifié) ; c'était faux.
- `remainOutTime` : temps de sortie restant, unité supposée en minutes ; `hypothesis` (hypothèse). La valeur 59940 (999 heures) est une valeur de substitution signifiant « pas d'estimation » et est affichée comme indisponible.
- `remainInputTime` : temps d'entrée/charge restant, unité supposée en minutes ; `hypothesis` (hypothèse). La valeur 59940 (999 heures) signifie « pas d'estimation » et est affichée comme indisponible.
- `packNum` : nombre de packs de batterie rapporté par le cloud (`derived`, dérivé ; aucun numéro de série de pack n'est exposé comme entité).

- `sf_pack_charge_total_kwh` (« Batterie chargée totale (calculée) ») et `sf_pack_discharge_total_kwh` (« Batterie déchargée totale (calculée) ») : énergie intégrée à partir de la puissance de la batterie entre deux interrogations (règle des trapèzes). Les écarts de plus de 180 secondes ne sont pas intégrés. `derived` (dérivé) ; activées par défaut. Le cloud ne fournit pas de compteur d'énergie pour la batterie : ce sont donc des estimations.
- `sf_pv_total_kwh` (« Énergie PV totale (calculée) ») : somme des quatre entrées PV (`sf_pv1_power_w` à `sf_pv4_power_w`), intégrée sur l'intervalle d'interrogation. `derived` (dérivée) ; activée par défaut ; pas une entité de diagnostic. Ouvert : comparaison avec les totaux journaliers de l'application.

## États et défauts

`packState`, `gridState`, `faultLevel` : codes d'état, signification non établie (`hypothesis` (hypothèses), catégorie de diagnostic). Observations et verdicts : [FINDINGS.fr.md](FINDINGS.fr.md), section 13.

## Valeurs en direct via MQTT

Le broker MQTT du cloud envoie des messages en direct pour le compteur (smart meter) et pour le SolarFlow. L'intégration ne fait que s'y abonner et ne publie jamais rien. La correspondance se trouve dans `map_mqtt_report` et `map_mqtt_energy` dans `mapping.py`.

| Message | Entité | Statut | Activée par défaut |
|---|---|---|---|
| Rapport du compteur (smart meter) | `meter_power_w`, `meter_energy_total_kwh`, `meter_phase1_w` à `meter_phase3_w` | comme les valeurs interrogées : `derived` (dérivé) | oui. Aucune nouvelle entité. |
| Propriétés/énergie SolarFlow | SOC, limites SOC, PV, charge/décharge, entrée AC/réseau, sortie maison/off-grid, limite de sortie et temps restants | dérivé ou hypothèse selon le champ | entités existantes uniquement |
| Données de pack SolarFlow | température, tension totale, tensions min/max des cellules et firmware | dérivé | entités existantes uniquement si un payload de pack est présent |
| Énergie SolarFlow | `sf_output_power_w` (champ MQTT `outputPower`) | `hypothesis` (hypothèse) | non |
| Énergie SolarFlow | `sf_charge_power_w` (champ MQTT `chargePower`) | `hypothesis` (hypothèse) | non |

- Les entités du compteur (smart meter) sont les mêmes entités que celles issues des interrogations. Une valeur en direct remplace la valeur interrogée tant qu'elle a au plus 120 secondes.
- Les deux entités SolarFlow sont créées à l'arrivée du premier message en direct, et non à la configuration. Elles n'ont pas de valeur interrogée. Après 120 secondes sans message en direct, elles affichent « unavailable ».
- Le sens des deux valeurs n'est **pas encore validé**.
- Le détail HTTP n'associe pas `outputPower` ni `chargePower`. Ils n'apparaissent qu'ici, à partir du message d'énergie MQTT.

## Non associés, avec la raison

| Groupe | Champs (exemples) | Raison |
|---|---|---|
| Moyennes de cycle | `solarInputPowerCycle`, `packInputPowerCycle`, `gridInputPowerCycle` | Moyennes ; les valeurs instantanées sont utilisées |
| Configuration | `smartMode`, `acMode`, `socLimit`, `panelNums`, `acCoupling` | Réglages, pas des mesures |
| Identifiants et métadonnées | `productType`, `bindId`, `clusterId`, `version`, `isDeleted` | Identifiants ou compteurs |
| Horodatages | `createTime`, `updateTime` | Pas encore utilisés |
| Doublons | pack `socLevel` (identique à `electricLevel`), pack `softVersion` (firmware sous forme de nombre, identique à la chaîne `version`) | Même information |
| Incertain | `solarPower1`, `solarPower2`, `energyPower`, `outputInversePower`, `hyperTmp` | Signification non établie ; nul ou sans information dans les tests |
| Absent de cet appareil | `gridOffPower2` | L'appareil n'a qu'une prise hors réseau ; le champ est toujours à 0 |
| Champs texte | noms, numéros de série, données réseau | Pas des mesures ; jamais enregistrés comme entités |

`outputPower` et `chargePower` ne sont pas associés depuis le détail HTTP. Le message d'énergie MQTT portant les mêmes noms de champs alimente les deux entités en direct ci-dessus.

Les numéros de série, les clés d'appareil et les adresses réseau ne sont jamais exposés comme entités.

## Identifiants d'entités qui ne correspondent pas au nom

Certains identifiants d'entités ont été créés avec un nom antérieur et n'ont pas été modifiés lors de la correction des noms. L'intégration affecte les valeurs par l'identifiant unique (clé de l'appareil et du champ), et non par l'identifiant d'entité. Les identifiants d'entités restent inchangés pour que les automatisations et les tableaux de bord ne cassent pas.

| Identifiant d'entité se termine par | Nom actuel | Clé | Remarque |
|---|---|---|---|
| `akku_ladeleistung` | Puissance de décharge de la batterie | `sf_pack_input_power_w` | L'identifiant indique la charge ; le champ mesure la décharge. |
| `akku_entladeleistung` | Puissance de charge de la batterie | `sf_pack_output_power_w` | L'identifiant indique la décharge ; le champ mesure la charge. |
| `netzeinspeisung` | Puissance d'entrée CA totale | `sf_grid_input_w` | L'identifiant suggère une injection réseau ; le champ observé est l'entrée CA du SolarFlow, pas l'injection ni le soutirage total du foyer. |

La cause est une nomination ancienne. Les renommages n'ont modifié que les noms affichés (voir [CHANGELOG.fr.md](../CHANGELOG.fr.md), 0.3.0b2 et 0.3.0b3).

## Vérification par rapport à l'appli

Le 2026-12-11, les valeurs des entités ci-dessous ont été comparées à l'appli (entrée PC le 2026-12-10). La méthode, les remarques et les points ouverts figurent dans [FINDINGS.fr.md](FINDINGS.fr.md), section 17.

| Entité (clé) | Heure du relevé | Appli | Intégration | Écart | Statut |
|---|---|---|---|---|---|
| Puissance PV1 (`sf_pv1_power_w`) | 09 h 12 | 110 W | 111 W | +1 W | `verified` (vérifié) |
| Puissance PV3 (`sf_pv3_power_w`) | 09 h 12 | 125 W | 126 W | +1 W | `verified` (vérifié) |
| Puissance PV2 (`sf_pv2_power_w`) | 2026-12-11, heure non notée | 0 W | 0 W | 0 W | `derived` (dérivé) |
| Puissance PV4 (`sf_pv4_power_w`) | 2026-12-11, heure non notée | 0 W | 0 W | 0 W | `derived` (dérivé) |
| Puissance PV totale (`sf_pv_power_w`) | vers 09 h 15 | 266 W | 270 W (entité directe ; recorder à 09 h 15 min 10 s) | +4 W | `verified` (vérifié) |
| Puissance de charge de la batterie (`sf_pack_output_power_w`) | 09 h 15 | 64 W | 67 W | +3 W | `verified` (vérifié) |
| Sortie vers la maison (`sf_home_power_w`) | vers 09 h 15 | 202 W | 203 W (entité HA directe) | +1 W | `verified` (vérifié) |
| Soutirage réseau du jour (`meter_energy_today_kwh`) | 09 h 21 | 29,03 kWh | 29,03 kWh | 0 kWh | `derived` (dérivé) |
| Entrée PC, énergie du jour (`sf_today_energy_kwh`) | 2026-12-10, 16 h 30 | 0,57 Wh | 0,57 Wh | 0 Wh | `hypothesis` (hypothèse) |

## Points ouverts

- PV2 et PV4 à des valeurs non nulles : pas encore comparés. D'autres comparaisons de la puissance PV totale, de la batterie et des champs de sortie sont nécessaires. L'ancien instantané à 11 W pour `solarInputPower` avec PV1–PV4 à 0 W reste inexpliqué ; la concordance à 09 h 15 ne prouve pas l'égalité avec les canaux. Les totaux journaliers ne sont pas encore comparés (voir [FINDINGS.fr.md](FINDINGS.fr.md), section 17).
- Le sens des valeurs en direct `sf_output_power_w` et `sf_charge_power_w` doit être comparé à l'appli.
- `sf_output_power_w` : un événement mesuré (800 W) indique une sortie vers la maison. Le statut reste `hypothesis` (hypothèse) pour l'instant, car le passer à `derived` (dérivé) activerait aussi l'entité par défaut. C'est une décision distincte.
- Sens de la décharge : le confirmer par une décharge sous charge connue, en enregistrant l'état de charge.
- `todayEnergy` : reproduire le bilan journalier de l'appli en Wh.
- Les messages MQTT peuvent contenir des champs pas encore utilisés. Seuls les champs listés ci-dessus sont utilisés.
