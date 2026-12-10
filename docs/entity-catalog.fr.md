# Catalogue des entités : SolarFlow 800 Pro2

> English primary version: [entity-catalog.md](entity-catalog.md) · Deutsche Fassung: [entity-catalog.de.md](entity-catalog.de.md) · Version française: this page · Versión en español: [entity-catalog.es.md](entity-catalog.es.md)

Cette page explique quels champs du cloud Zendure pour le SolarFlow 800 Pro2 deviennent des entités, et pourquoi les autres ne le deviennent pas. La correspondance faisant foi se trouve dans `custom_components/zendure_cloud/client/mapping.py`. Un test (`tests/test_mapping.py`, classe `FieldCoverageTest`) échoue si un nouveau champ du cloud apparaît sans être associé ni listé avec une raison. Les valeurs en direct du broker MQTT ont leur propre section ci-dessous.

## Valeurs de statut

| Statut | Signification | Activée par défaut |
|---|---|---|
| `verified` (vérifié) | Comparé à la valeur affichée dans l'appli Zendure | oui |
| `derived` (dérivé) | Découle de la structure de la réponse ou d'une mesure cohérente | oui |
| `hypothesis` (hypothèse) | Plausible d'après le nom du champ ou l'étiquette, non validé | non |

Un nom d'entité qui se termine par « (unverified) » indique une signification qui n'est pas encore confirmée par rapport à l'appli. Les noms ne sont que des noms d'affichage : les clés d'entité et les identifiants uniques ne changent pas.

## Entrées PV

Le cloud signale quatre entrées PV (`pvNum` = 4) avec les champs `pvPower1` à `pvPower4`, et le total `solarInputPower`. Toutes sont désormais des entités. Leurs valeurs étaient nulles dans toutes les interrogations jusqu'à présent (pas de soleil en décembre), donc l'affectation des canaux n'est pas validée.

## Batterie

- État de charge et limites : `electricLevel`, `minSoc`, `socSet` (`derived` (dérivé) : cohérents avec la tension de la batterie et les limites ; pas encore comparés à l'appli).
- Température : `maxTemp` du pack de batterie (`hypothesis` (hypothèse) : l'unité est contestée. La documentation du cloud indique des kelvins, d'autres projets utilisent la formule avec décalage).
- Tension : `totalVol` du pack en 0,01 V (`derived` (dérivé) ; cohérent avec les tensions de cellules `maxVol` et `minVol`, qui sont aussi en 0,01 V).
- Charge et décharge : le flux A (`outputPackPower`) correspond à la puissance de charge et le flux B (`packInputPower`) à la puissance de décharge. D'autres projets externes concordent sur ce sens ; la documentation du cloud nomme les champs sans indiquer de sens. L'appli affichait 11 W en charge, ce qui correspond au flux A. Le seul événement de décharge mesuré correspondait au flux B (799 W avec chute de tension), mais l'état de charge a augmenté dans la même minute et le flux A indiquait 0 W à ce moment-là. Le sens de décharge est donc étayé, mais **pas encore entièrement confirmé**.
- `sf_battery_power_w` est le flux A moins le flux B : positif en charge, négatif en décharge. C'est le signe inverse de la valeur de batterie dans l'intégration Home Assistant de Zendure.
- Firmware : la chaîne de version `version` du pack (`derived` (dérivé)).

## Sortie, réseau et limites

`outputHomePower` (entité « Output to home ») est `derived` (dérivé) : un événement mesuré a affiché 799 W, ce qui correspond à la sortie MQTT. La prise hors réseau `gridOffPower` (entité « Off-grid outlet ») est `verified` (vérifié) par confirmation de l'utilisateur : l'appareil dispose d'une seule prise hors réseau. `gridOffPower2` n'est pas présent sur cet appareil et n'est pas associé. Les autres champs de sortie et de réseau (`gridInputPower`, `acOutputPower`, `dcOutputPower`, `invOutputPower`) ainsi que les puissances disponibles (`chargeAvailPower`, `dischargeAvailPower`) sont `hypothesis` (hypothèses). `outputLimit` et `inverseMaxPower` sont `derived` (dérivés).

## Énergie et temps

- `todayEnergy` : énergie du jour en Wh ; `hypothesis` (hypothèse), non vérifié. La valeur est restée à 0,57 Wh pendant une décharge de 10 minutes et ne correspond pas au bilan journalier de l'appli (239 Wh en entrée, 77 Wh en sortie). L'entité est désactivée par défaut. Les versions antérieures de cette page le listaient comme `verified` (vérifié) ; c'était faux.
- `remainOutTime` : temps de sortie restant, unité supposée en minutes ; `hypothesis` (hypothèse). La valeur 59940 (999 heures) est une valeur de substitution signifiant « pas d'estimation » et est affichée comme indisponible.

## États et défauts

`packState`, `gridState`, `faultLevel` : codes d'état, signification non établie (`hypothesis` (hypothèses), catégorie de diagnostic).

## Valeurs en direct via MQTT

Le broker MQTT du cloud envoie des messages en direct pour le compteur (smart meter) et pour le SolarFlow. L'intégration ne fait que s'y abonner et ne publie jamais rien. La correspondance se trouve dans `map_mqtt_report` et `map_mqtt_energy` dans `mapping.py`.

| Message | Entité | Statut | Activée par défaut |
|---|---|---|---|
| Rapport du compteur (smart meter) | `meter_power_w`, `meter_energy_total_kwh`, `meter_phase1_w` à `meter_phase3_w` | comme les valeurs interrogées : `derived` (dérivé) | oui. Aucune nouvelle entité. |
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

## Points ouverts

- Les valeurs des entrées PV, de la puissance de la batterie et des champs de sortie doivent être comparées à l'appli en plein jour, et pendant la charge et la décharge de la batterie.
- Le sens des valeurs en direct `sf_output_power_w` et `sf_charge_power_w` doit être comparé à l'appli.
- `sf_output_power_w` : un événement mesuré (800 W) indique une sortie vers la maison. Le statut reste `hypothesis` (hypothèse) pour l'instant, car le passer à `derived` (dérivé) activerait aussi l'entité par défaut. C'est une décision distincte.
- Sens de la décharge : le confirmer par une décharge sous charge connue, en enregistrant l'état de charge.
- `todayEnergy` : reproduire le bilan journalier de l'appli en Wh.
- Les messages MQTT peuvent contenir des champs pas encore utilisés. Seuls les champs listés ci-dessus sont utilisés.
