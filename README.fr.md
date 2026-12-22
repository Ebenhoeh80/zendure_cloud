[English](README.md) · [Deutsch](README.de.md) · [Español](README.es.md)

# Zendure Cloud (lecture seule) — Home Assistant

[![HACS](https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge)](https://github.com/hacs/default)
[![GitHub Release](https://img.shields.io/github/v/release/Ebenhoeh80/zendure_cloud?style=for-the-badge&color=blue)](https://github.com/Ebenhoeh80/zendure_cloud/releases)
[![Tests](https://github.com/Ebenhoeh80/zendure_cloud/actions/workflows/tests.yml/badge.svg)](https://github.com/Ebenhoeh80/zendure_cloud/actions/workflows/tests.yml)
[![Licence : Apache-2.0](https://img.shields.io/badge/Licence-Apache%202.0-green.svg?style=for-the-badge)](LICENSE)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2026.10+-41BDF5.svg?logo=home-assistant&logoColor=white)](https://www.home-assistant.io)

Une intégration Home Assistant en lecture seule qui apporte les **mesures cloud Zendure** dans les tableaux de bord, l'historique et les automatisations.
Elle utilise l'interrogation du cloud et les mises à jour MQTT en direct — aucun protocole local ni aucune commande d'appareil.

**Statut de release :** `1.0.3` est le candidat stable publié en lecture seule. Le statut actuel est documenté dans [l'état de release 1.0.2](docs/RELEASE_STATUS_1_0_2.md) ; les preuves datées 1.0.1 restent dans [l'évaluation de préparation 1.0](docs/1.0_RELEASE_READINESS.md).

**Stable en lecture seule.** L'interface cloud n'est pas documentée officiellement. La version 1.0.2 est déclarée dans [`manifest.json`](custom_components/zendure_cloud/manifest.json) ; le domaine est `zendure_cloud`. Licence : Apache License 2.0. Non affiliée à Zendure.

---

## Démarrage rapide

1. Ouvrez Zendure Cloud via le [lien HACS direct](https://my.home-assistant.io/redirect/hacs_repository/?owner=Ebenhoeh80&repository=zendure_cloud&category=integration) ou recherchez **Zendure Cloud (read-only)** dans le Marketplace HACS. Jusqu'à la fin de l'examen du catalogue par défaut, ajoutez `Ebenhoeh80/zendure_cloud` comme dépôt personnalisé de catégorie **Intégration**.
2. Installer **Zendure Cloud (lecture seule)** puis redémarrer Home Assistant.
3. Ouvrir **Paramètres > Appareils et services**, sélectionner **Ajouter une intégration** et rechercher `Zendure Cloud (read-only)`.
4. Saisir le compte et le mot de passe Zendure. L’intégration est en lecture seule : elle n’envoie aucune commande et ne publie aucun message MQTT.

> **Avant la configuration:** le mot de passe du compte est stocké localement dans l’entrée de configuration de Home Assistant. L’intégration interroge le cloud et utilise également une connexion MQTT pour les valeurs en direct. Aucun résultat n’est adapté à une facturation ou à une décision matérielle sans étalonnage et vérification indépendante.

## Fonctionnalités

- **Cloud en lecture seule** — aucun réglage modifié et aucune commande d'appareil.
- **Interrogation du cloud plus valeurs MQTT en direct** — toutes les 60 secondes par défaut, avec mises à jour MQTT entre les interrogations si le broker est disponible.
- **Mesures par pack de batterie** — SOC, puissance, courant, état et état de chauffage pour chaque pack rapporté (packs 1–8); aucun numéro de série de pack n'est affiché.
- **Statut HEMS** — un capteur binaire par SolarFlow indique un battement MQTT `properties/energy` reçu durant les 60 dernières secondes.
- **Appareils propres et partagés** — compte principal ainsi qu'accès invité ou famille.
- **Statut de preuve** — chaque capteur expose `evidence_status` : `verified`, `derived` ou `hypothesis`.
- **Hypothèses désactivées par défaut** — les champs non confirmés sont créés, mais désactivés.
- **Diagnostics et reconfiguration** — réparation de connexion, intervalle d'interrogation, accès au compte et diagnostics expurgés.

## Appareils pris en charge

| Appareil | Type de produit | Statut |
|---|---:|---|
| Smart Meter D0 | 25 | Pris en charge |
| SolarFlow 800 Pro2 | 22 | Pris en charge |
| Autres appareils Zendure | — | Non pris en charge |

Voir [docs/entity-catalog.fr.md](docs/entity-catalog.fr.md) pour les correspondances champs-entités et le statut de preuve.

## Fonctions prises en charge

- Lire les entités de puissance, d'énergie, de batterie et PV.
- Suivre les valeurs en direct du Smart Meter et les valeurs MQTT du SolarFlow.
- Utiliser les entités dans les tableaux de bord, l'historique, le tableau de bord énergie et les automatisations en lecture seule.
- Configurer l'intervalle d'interrogation et reconfigurer les identifiants du compte.

Aucun protocole local, écriture cloud, publication MQTT ou contrôle d'appareil n'est pris en charge.

## Mises à jour des données / interrogation

- **Interrogation :** toutes les 60 secondes par défaut ; réglable de 10 à 300 secondes.
- **MQTT :** les valeurs en direct sont utilisées pendant 120 secondes après leur arrivée ; ensuite, la valeur interrogée ou l'état indisponible reprend selon l'entité.
- Un intervalle plus court augmente la charge de requêtes vers le cloud.

## Cas d'usage

- Surveiller l'état de charge et les puissances batterie/PV du SolarFlow.
- Suivre la puissance et l'énergie du Smart Meter dans le temps.
- Recevoir une alerte de batterie faible ou d'écart inhabituel.
- Utiliser des mesures compatibles, en lecture seule, dans les tableaux de bord et le tableau de bord énergie.

## Notes connues et limites

- Les interfaces Zendure ne sont pas documentées et peuvent changer.
- Les valeurs ne sont pas étalonnées et ne doivent pas servir à la facturation.
- Aucun accès local aux appareils n'est utilisé.
- Les sessions d'application et le partage de compte peuvent affecter la connexion ; voir **Comptes et application Zendure**.
- Lorsque **Ajouter au HEMS** est désactivé dans l'application Zendure, les listes de compte ou de système peuvent omettre temporairement le SolarFlow. Les entrées existantes du registre Home Assistant sont conservées et l'endpoint de détail en lecture seule est interrogé directement.
- Le comportement MQTT est décrit dans **Sécurité et confidentialité**.

---

## Prérequis

- Un compte Zendure : le compte principal qui possède le système, ou un compte invité auquel le système est partagé.
- La clé RSA publique du protocole de l'application Android Zendure est intégrée à cette intégration et visible dans le code source et le ZIP publié. Ce n'est pas un identifiant de compte. Elle provient du protocole de l'application version 7.2.0 ; les variantes d'autres plateformes ou régions n'ont pas été vérifiées indépendamment. Une rotation ou modification côté serveur nécessitera une mise à jour.
- Home Assistant 2026.10.0 ou plus récent, comme déclaré dans [`hacs.json`](hacs.json).

## Installation

### HACS (Marketplace)

[Ouvrir Zendure Cloud dans HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=Ebenhoeh80&repository=zendure_cloud&category=integration), puis installez **Zendure Cloud (read-only)** et redémarrez Home Assistant.

Tant que le dépôt n'est pas publié dans le catalogue par défaut HACS/Marketplace :

1. Dans HACS, ouvrez le menu, choisissez **Dépôts personnalisés** et ajoutez `Ebenhoeh80/zendure_cloud` avec la catégorie **Intégration**.
2. Installez **Zendure Cloud (read-only)** et redémarrez Home Assistant.

### Manuelle

1. Copiez `custom_components/zendure_cloud/` dans le dossier `custom_components` de votre configuration Home Assistant.
2. Redémarrez Home Assistant.

## Configuration

1. Allez dans **Paramètres, Appareils et services**, sélectionnez **Ajouter une intégration** et recherchez « Zendure Cloud (read-only) ».
2. Saisissez le compte et le mot de passe ; aucun champ de clé d'application n'est affiché.
3. Avant l'enregistrement, l'intégration vérifie la connexion avec la clé intégrée et la liste des appareils.

**Compte invité.** Le système doit être partagé avec le compte invité. Le compte invité voit alors les mêmes appareils que le compte principal.

**Une entrée par ensemble d'appareils.** Une seconde entrée pour les mêmes appareils est refusée avec un message. Utilisez l'entrée existante, ou supprimez-la d'abord.

**Modifier les identifiants de connexion.** Paramètres, Appareils et services, Zendure Cloud, les trois points, **Reconfigurer**. La même clé publique intégrée est utilisée ; seuls le compte et le mot de passe sont modifiables.

**Se reconnecter.** Si le cloud refuse le mot de passe enregistré, Home Assistant crée la réparation "Zendure sign-in required" et demande à nouveau le mot de passe. Ouvrez la réparation et reconnectez-vous. La réparation disparaît après une connexion réussie.

## Intervalle d'interrogation

L'intégration interroge le cloud Zendure à intervalle fixe. Pour le modifier, ouvrez **Paramètres > Appareils et services > Zendure Cloud (read-only) > Configurer** et réglez le champ **Intervalle d'interrogation**.

- **Valeur par défaut :** 60 secondes. **Plage :** 10 à 300 secondes.
- **Charge pour le cloud.** Un intervalle plus court envoie davantage de requêtes au cloud Zendure. Conservez la valeur par défaut, sauf si vous avez besoin de mises à jour plus rapides.

## Comptes et application Zendure

Lisez ceci avant de configurer l'intégration. Cela explique ce qui se passe avec l'application Zendure sur votre téléphone.

### Ce que nous avons observé

- **Une seule connexion à la fois.** Dans nos tests, la connexion à un compte Zendure avec l'intégration **a déconnecté l'application Zendure** du téléphone qui utilisait le même compte. Vous devez alors vous reconnecter à l'application.
- **Pourquoi c'est important.** L'intégration se connecte une fois au démarrage, et à nouveau seulement lorsque le cloud n'accepte plus la session, par exemple après un changement de mot de passe. Toutes les autres mises à jour utilisent la même session. La déconnexion de l'application a donc lieu à la configuration et à chaque nouvelle connexion, pas toutes les minutes.
- **Non vérifié par ce projet :** si Zendure n'autorise qu'une seule session par compte dans tous les cas. Nous ne rapportons que ce que nous avons observé.

### Option 1 : utiliser votre compte principal

C'est la configuration la plus simple. Saisissez le compte principal dans l'intégration.

- L'intégration voit votre système et tous ses appareils.
- À chaque connexion de l'intégration, l'application Zendure de votre téléphone est déconnectée. Reconnectez-vous ensuite à l'application.

Utilisez cette option si vous ne voyez pas d'inconvénient à vous reconnecter de temps en temps à l'application.

### Option 2 : un second compte avec accès partagé (idée recommandée)

L'idée : l'intégration utilise un **second compte Zendure**, et votre compte principal partage le système avec lui. Vous continuez à utiliser l'application avec votre compte principal, et l'intégration utilise le second compte.

Étapes (les noms exacts des menus dépendent de la version de l'application, donc cherchez « share » ou « family » dans l'application) :

1. **Créez un second compte.** Utilisez une seconde adresse e-mail. Un alias de votre propre adresse (par exemple `you+zendure@example.com`) fonctionne généralement, si votre fournisseur de messagerie le prend en charge.
2. **Partagez le système.** Dans l'application Zendure, connecté avec votre compte **principal**, ouvrez le système et partagez-le avec le second compte. L'application peut appeler cela accès famille ou accès invité.
3. **Vérifiez le partage.** Connectez-vous une fois à l'application Zendure avec le second compte et vérifiez qu'elle affiche les mêmes appareils. Vous pouvez ensuite vous déconnecter de l'application avec le second compte.
4. **Ajoutez l'intégration avec le second compte.** Saisissez uniquement le second compte et son mot de passe ; la clé publique intégrée est utilisée automatiquement.

Ce que cela vous apporte :

- Votre compte principal reste connecté sur votre téléphone. L'intégration ne se connecte pas au compte principal.
- Le second compte n'est utilisé que par Home Assistant. Si l'intégration s'y connecte, seule la session d'application du second compte est concernée.
- L'intégration ne fait que lire les données. Elle ne modifie jamais votre système.

Points à connaître avant de vous y fier :

- **Pas encore vérifié sur un téléphone :** si votre application principale reste connectée pendant que l'intégration utilise le second compte. Testez-le une fois après la configuration, et signalez le résultat dans une issue si c'est différent.
- **L'accès est accordé au second compte.** Quiconque connaît le mot de passe du second compte peut voir le système partagé. Utilisez un mot de passe fort et unique pour ce compte.
- **Vous pouvez révoquer le partage à tout moment** dans l'application Zendure. L'intégration perd alors l'accès aux appareils.
- **Le partage est configuré par le propriétaire.** Le second compte ne peut pas partager le système avec lui-même.

Si le partage n'est pas possible pour votre système ou votre version de l'application, utilisez l'option 1.

### Résumé

| Configuration | Application sur le téléphone | Ce que vous faites |
| :--- | :--- | :--- |
| Compte principal | Déconnectée lorsque l'intégration se connecte | Reconnectez-vous à l'application après la configuration et après chaque nouvelle connexion |
| Second compte avec accès partagé | Le compte principal reste connecté (à tester) | Configurez le partage une fois, puis utilisez l'intégration avec le second compte |

## Entités

Les noms des entités proviennent des traductions de l'intégration. La liste complète se trouve dans [docs/entity-catalog.md](docs/entity-catalog.fr.md).

| Groupe | Exemples | Statut | Activée par défaut |
|---|---|---|---|
| Smart Meter D0 | Puissance totale, puissance par phase (1 à 3), énergie totale, injection totale, énergie du jour, injection du jour | `derived` | oui |
| Batterie SolarFlow | État de charge, état de charge minimal et cible, tension de la batterie, tensions des cellules, puissance de charge et de décharge, totaux d'énergie de charge et de décharge (calculés), firmware | `verified`, `derived` | oui |
| Sortie et limites SolarFlow | Puissance d'entrée CA, limite de sortie, puissance maximale de l'onduleur, nombre d'entrées PV | `derived` | oui |
| SolarFlow, vérifié ou dérivé | Sortie vers la maison (`verified`), prise hors réseau (`derived`, comparaison de puissance ouverte), puissance PV totale, entrées PV 1 et 3 (`verified`), entrées PV 2 et 4 (`derived`, 0 W seulement) | `verified`, `derived` | oui |
| SolarFlow, énergie PV totale | Énergie PV totale (calculée) : somme des quatre entrées PV | `derived` | oui |
| SolarFlow, non vérifié | Puissance de la batterie (somme), sortie AC et DC, durée de sortie restante, énergie du jour (Wh), codes d'état | `hypothesis` | non |
| Statut HEMS du SolarFlow | Capteur binaire `sf_hems_active` par SolarFlow ; on signifie qu'un battement MQTT `properties/energy` frais est arrivé dans les 60 secondes | `derived` | oui |
| Valeurs en direct via MQTT | Les valeurs du Smart Meter mettent à jour les entités existantes. La puissance de sortie et la puissance de charge du SolarFlow sont deux nouvelles entités. | `derived` (Smart Meter) ; `hypothesis` (SolarFlow) | oui (Smart Meter) ; non (SolarFlow) |

La puissance PV totale (`solarInputPower`, `sf_pv_power_w`) est vérifiée par une comparaison approximativement simultanée le 2026-12-11 vers 09 h 15 : l'appli indiquait 266 W et l'entité Home Assistant directe 270 W (recorder à 09 h 15 min 10 s). Elle est activée par défaut pour les nouvelles installations ; les entrées existantes du registre conservent leur réglage. Cela ne vérifie ni l'énergie PV calculée ni ne résout l'ancien écart de 11 W avec les canaux.

La sortie vers la maison (`outputHomePower`, `sf_home_power_w`) est vérifiée par une comparaison approximativement simultanée le 2026-12-11 vers 09 h 15 : appli 202 W, entité Home Assistant directe 203 W. Ce n'est ni la consommation totale ni la puissance de la batterie seule ; cela ne confirme pas le sens du soutirage ou de l'injection réseau.

L'entrée CA du SolarFlow (`gridInputPower`, `sf_grid_input_w`) est `derived` (dérivée) d'une phase naturelle de charge le 2026-12-11 vers 16 h 38 min 20 s : 1000 W contre environ 999,7 W à une prise de mesure. Pas de comparaison avec l'appli ni de validation des autres modes ; la prise affiche des valeurs positives dans les deux sens. Ce n'est ni l'injection réseau ni le soutirage total du foyer. Activée par défaut pour les nouvelles installations ; les entrées existantes du registre conservent leur réglage.

Les deux entités MQTT du SolarFlow apparaissent après le premier message en direct. Voir [Sources de données et fraîcheur](#sources-de-données-et-fraîcheur).

## Tableau de bord énergie

L'intégration fournit deux totaux calculés de la batterie pour le tableau de bord énergie de Home Assistant :

- **Batterie chargée totale (calculée) :** énergie entrée dans la batterie.
- **Batterie déchargée totale (calculée) :** énergie sortie de la batterie.

Ajoutez-les dans la section batterie du tableau de bord énergie : le total chargé comme énergie entrant dans la batterie, le total déchargé comme énergie sortant de la batterie.

- Les valeurs sont **calculées** à partir de la puissance de la batterie. Ce sont des estimations, pas des relevés de compteur. Comparez-les à l'application Zendure avant de vous y fier.
- L'énergie PV totale (calculée) est la somme des quatre entrées PV et est intégrée de la même façon. Elle est `derived` (dérivée) et activée par défaut pour les nouvelles installations. Dans le tableau de bord énergie, vous pouvez la choisir comme source solaire ; sélectionnez-la par son nom affiché, pas par son identifiant d'entité. Pour les installations existantes, l'entité conserve son état d'activation actuel. La valeur est une estimation ; elle n'est pas encore comparée aux totaux journaliers de l'application.
- **Installations existantes :** les capteurs auxiliaires que vous avez créés pour les totaux de la batterie ne sont plus nécessaires. Vérifiez d'abord les nouveaux capteurs par rapport à l'application, puis supprimez les capteurs auxiliaires si vous ne les utilisez plus.
- **Sources réseau du Smart Meter D0 :** utilisez `meter_energy_today_kwh` pour le soutirage réseau et `meter_export_today_kwh` pour l'injection dans les vues périodiques du tableau de bord énergie. Sélectionnez-les par leur nom traduit ; une installation existante peut utiliser un autre namespace d'entité.

| Entité | Signification | Usage dans le tableau de bord énergie |
|---|---|---|
| `meter_energy_today_kwh` | Énergie soutirée du réseau aujourd'hui | Vue du soutirage journalier |
| `meter_export_today_kwh` | Énergie injectée dans le réseau aujourd'hui | Vue de l'injection journalière |
| `meter_energy_total_kwh` | Compteur cumulatif à vie du soutirage | Diagnostic et historique ; pas une valeur de période |
| `meter_export_total_kwh` | Compteur cumulatif à vie de l'injection | Diagnostic et historique ; pas une valeur de période |

Une valeur comme `19859 kWh` est un compteur cumulatif, soit `19,859 MWh` depuis sa base. Ce n'est pas une consommation journalière ou annuelle. N'utilisez pas les compteurs cumulatifs comme source périodique. Les deux valeurs journalières utilisent `TOTAL` avec un `last_reset` à minuit UTC (01:00 CET / 02:00 CEST), afin que la remise à zéro de 1 h soit reconnue comme reset. L'injection du jour reste à confirmer avec l'application Zendure ; les anciennes statistiques négatives ne sont pas réécrites rétroactivement.

## État des preuves

Les affirmations publiques utilisent cette nomenclature :

- **verified** — comportement vérifié à plusieurs reprises ou de façon indépendante ;
- **measured** — mesure en direct avec date, source ou environnement de test ;
- **derived** — calculé ou déduit à partir de valeurs observées ;
- **hypothesis** — plausible mais non confirmé ;
- **unknown** — aucune preuve ; ne constitue pas une garantie d’implémentation ou de prise en charge.

Les preuves en direct, unitaires, simulées et matérielles restent séparées. Les exemples et comparaisons ouvertes sont conservés dans le [catalogue des entités](docs/entity-catalog.fr.md) et dans les [résultats](docs/FINDINGS.fr.md). Une comparaison avec l’application ne rend pas automatiquement vérifiées toute une gamme de produits ou tous les modes de fonctionnement.

## Sources de données et fraîcheur

- **Interrogation du cloud.** À l'intervalle d'interrogation (60 secondes par défaut, voir la section Intervalle d'interrogation), avec une session par compte. Une nouvelle connexion n'a lieu que lorsque le cloud rejette la session.
- **Valeurs en direct via MQTT.** Après la connexion, l'intégration se connecte au broker MQTT du cloud, si la réponse de connexion contient les données du broker. Elle s'abonne aux messages du Smart Meter et du SolarFlow. Elle ne fait que s'abonner et ne publie jamais rien.
- Les valeurs en direct mettent à jour les entités entre deux interrogations. Une valeur en direct de plus de 120 secondes n'est plus utilisée. Les entités qui proviennent aussi de l'interrogation affichent alors à nouveau la valeur interrogée. Les deux entités MQTT du SolarFlow n'ont pas de valeur interrogée et affichent "unavailable" à la place. Si la requête de détail du cloud pour un appareil échoue, ses dernières valeurs restent au maximum 120 secondes, puis ses entités affichent "unavailable".

- Sans données de broker dans la réponse de connexion, ou si le broker refuse la connexion, seule l'interrogation fonctionne. La connexion MQTT se rétablit automatiquement, avec des attentes allant jusqu'à 5 minutes.
- La configuration est limitée à 65 secondes au total. Chaque requête vers le cloud est limitée à 30 secondes.

## Sécurité et confidentialité

- **Stocké en clair.** Le mot de passe du compte est stocké en clair dans l'entrée de configuration Home Assistant. Le stockage est local, mais non chiffré. Toute personne ayant accès à votre configuration Home Assistant ou à une sauvegarde peut le lire. La clé publique de l'application est dans le code source et n'est pas un identifiant de compte ; la migration des entrées version 1 supprime une copie si elle correspond à la clé intégrée. Les anciennes clés personnalisées différentes sont conservées pour compatibilité.
- **MQTT configurable.** TCP clair sur le port 1883 reste le mode de compatibilité. Le TLS sur le port 8883 est facultatif et vérifie la liste autorisée des hôtes MQTT Zendure, la RootCA EMQ épinglée, la validité feuille/émetteur et les signatures RSA. Le broker live utilise une RootCA privée sans SAN DNS public ; la vérification du nom d'hôte public est donc désactivée après le preflight séparé de l'hôte et de la chaîne. La connexion Paho exige toutefois une chaîne de certificat signée par la RootCA épinglée. Les identifiants du broker et le jeton de session ne sont ni écrits dans les journaux ni exportés dans les diagnostics.
- **Journaux.** L'intégration n'écrit ni le mot de passe ni les jetons dans le journal de Home Assistant.
- **Diagnostics.** Le téléchargement des diagnostics masque le compte, le mot de passe, la clé de l'application ainsi que l'identifiant et le titre de l'entrée. Les appareils n'apparaissent que sous les noms `device_1`, `device_2` etc., sans identifiants ni noms d'appareils.
- **Aucune commande, rien n'est publié.** L'intégration n'envoie au cloud que des requêtes de lecture. Elle ne publie rien sur le broker MQTT.

## Limites et risques

- **Interfaces non documentées.** Zendure ne documente pas les interfaces du cloud. Elles peuvent changer sans préavis. L'intégration cesse alors de fonctionner.
- **Signature des requêtes issue de l'application.** La signature des requêtes provient de l'application Zendure. Un changement côté serveur casse l'intégration.
- **Une session par compte.** Dans nos tests, la connexion ici a déconnecté l'application Zendure de votre smartphone. Reconnectez-vous ensuite à l'application.
- **Conditions d'utilisation.** Le projet ne vérifie pas si les conditions d'utilisation de Zendure autorisent l'accès automatisé. Vous décidez vous-même d'utiliser ou non l'intégration.
- **Pas d'accès local.** L'intégration ne communique qu'avec le cloud Zendure. Elle n'atteint pas les appareils de votre réseau.
- **Non étalonnées.** Les valeurs ne sont pas étalonnées. Ne les utilisez pas pour la facturation.
- **Non confirmé :**
  - le sens des flux de la batterie. Le flux de charge a correspondu une fois à l'application (11 W pendant la charge). La charge à partir du surplus PV n'a pas été vérifiée ; une phase naturelle de charge CA a été observée sans comparaison avec l'appli. Le flux de décharge est dérivé de sources externes et d'un événement mesuré, et n'a pas été comparé à l'application,
  - la puissance de la batterie (somme, positive = charge) et les valeurs en direct de sortie et de charge, qui restent des hypothèses,
  - l'énergie du jour en Wh : le bilan quotidien de l'application n'a pas été reproduit,
  - l'affectation des canaux PV,
  - la remise à zéro quotidienne des compteurs journaliers du Smart Meter,
  - les unités de certains champs,
  - la signification des codes d'état (`packState`, `gridState`, `faultLevel`).

## Exemples

Une notification lorsque la batterie reste sous 20 % pendant cinq minutes. L'automatisation envoie seulement un message. Elle n'agit sur aucun appareil.

```yaml
alias: Batterie SolarFlow faible
description: Notification lorsque l'état de charge de la batterie reste sous 20 % pendant plus de cinq minutes. L'automatisation envoie seulement un message.
triggers:
  - trigger: numeric_state
    entity_id: sensor.solarflow_800_pro2_akku_ladestand
    below: 20
    for: "00:05:00"
actions:
  - action: notify.mobile_app_your_phone  # remplacer par votre service de notification
    data:
      message: "La batterie SolarFlow est sous 20 %."
```

L'identifiant de l'entité dépend du nom de votre appareil et de la langue de Home Assistant. Vérifiez-le dans Paramètres > Appareils et services > Entités avant d'utiliser cet exemple.

## Désinstallation

1. Allez dans **Paramètres > Appareils et services**, ouvrez **Zendure Cloud (read-only)**, ouvrez le menu à trois points et choisissez **Supprimer**.
2. Facultatif : dans HACS, ouvrez l'intégration, utilisez le menu à trois points et supprimez-la. Pour une installation manuelle, supprimez le dossier `custom_components/zendure_cloud/` de votre configuration Home Assistant.
3. Redémarrez Home Assistant.

- La suppression de l'entrée retire l'accès de l'intégration au cloud Zendure. L'application Zendure et votre système ne sont pas modifiés, car l'intégration ne fait que lire les données.
- Après la suppression, les entités de cette intégration n'apparaissent plus dans le registre des entités.

## Dépannage

| Ce que vous voyez | Que faire |
|---|---|
| "These devices are already set up through another entry." | Utilisez cette entrée, ou supprimez-la d'abord. |
| Réparation "Zendure sign-in required" | Ouvrez la réparation et reconnectez-vous. La réparation disparaît après une connexion réussie. |
| "The Zendure cloud did not answer in time." | Vérifiez que votre hôte Home Assistant a accès à Internet et peut résoudre `app.zendure.tech`. Réessayez ensuite. |
| "Sign-in was rejected. Check the account and the password." | Utilisez le même compte et le même mot de passe que dans l'application Zendure. |
| « La clé publique Zendure intégrée est invalide. » | Mettez à jour l'intégration. Si l'erreur persiste, signalez-la avec des diagnostics expurgés. |
| "No devices were found for this account." | Vérifiez que les appareils sont attribués au compte dans l'application Zendure. Un compte invité a besoin que le système lui soit partagé. |
| "This login belongs to a different Zendure account than the one set up." | Utilisez le compte d'origine, ou supprimez cette entrée et configurez l'autre compte. |
| Les entités affichent "unavailable" | Téléchargez les diagnostics (menu de l'entrée, Télécharger les diagnostics). Ils affichent les dernières valeurs et le statut de chacune, sans identifiants. |

## Documentation

Commencez par l’[index de documentation](docs/README.md), puis utilisez :

- [Notes d’ingénierie](docs/ENGINEERING.fr.md) : architecture, modes de défaillance et contrôles qualité.
- [Notes sur l'API](docs/API.fr.md) : les interfaces du cloud que l'intégration lit, en lecture seule.
- [Constats](docs/FINDINGS.fr.md) : quels champs du cloud sont vérifiés, dérivés ou ouverts, avec les preuves pour chacun.
- [Catalogue des entités](docs/entity-catalog.fr.md) : quel champ du cloud devient quelle entité, et pourquoi d'autres ne le font pas.
- [Publier une version](RELEASING.fr.md) : étapes pour publier une version.
- [Prochaines étapes](docs/NEXT_STEPS.md) : travail priorisé et approbations d'écriture publique.
- [Prochaines étapes](docs/NEXT_STEPS.md) : travail priorisé et approbations d'écriture publique.
- [Feuille de route](docs/roadmap.fr.md) : travaux prévus.

## Développement

```
pip install -r requirements-test.txt
python -m pytest
python -m ruff check custom_components tests tests_ha
python -m ruff format --check custom_components tests tests_ha
```

- Les tests dans `tests/` s'exécutent sans Home Assistant.
- Les tests dans `tests_ha/` utilisent le harnais de test de Home Assistant, qui nécessite Linux (il utilise `fcntl`).
- Les modifications sont listées dans [CHANGELOG.md](CHANGELOG.fr.md). Les étapes de publication se trouvent dans [RELEASING.md](RELEASING.fr.md). Le travail prévu se trouve dans [docs/roadmap.md](docs/roadmap.fr.md).

## Contribution, sécurité et support

- Contribution : [CONTRIBUTING.md](CONTRIBUTING.fr.md)
- Problèmes de sécurité : merci de les signaler de manière confidentielle, voir [SECURITY.md](SECURITY.fr.md)
- Support : [SUPPORT.md](SUPPORT.fr.md)
- Code de conduite : [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.fr.md)

## Licence

Apache License 2.0. Voir [LICENSE](LICENSE).

## Avertissement et marques

- Ce projet est une intégration indépendante et non officielle. Il n'est ni affilié à Zendure, ni approuvé ou soutenu par Zendure.
- « Zendure » et les noms de produits sont des marques de leurs titulaires. Ils ne servent qu'à décrire la compatibilité.
- Le logiciel est fourni « en l'état », sans garantie. Utilisez-le à vos propres risques. La licence Apache 2.0 exclut la garantie et la responsabilité dans la mesure permise par la loi. La responsabilité pour faute intentionnelle, négligence grave et dommages corporels ne peut pas être exclue dans toutes les juridictions.
