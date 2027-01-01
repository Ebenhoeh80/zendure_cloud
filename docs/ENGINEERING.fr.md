# Ingénierie : architecture, flux de données, erreurs et contrôles qualité

> Français · English primary: [ENGINEERING.md](ENGINEERING.md) · Deutsch: [ENGINEERING.de.md](ENGINEERING.de.md) · Español: [ENGINEERING.es.md](ENGINEERING.es.md)

> **Implémentation actuelle :** commit `2e5913d`, ligne de release `v2.1.0`, uniquement interrogation HTTPS du cloud. Les preuves historiques MQTT restent datées dans les changelogs/releases et ne décrivent pas l'architecture actuelle.

## Architecture

- `client/api.py` : connexion, liste des appareils propres/partagés, HEMS, SolarFlow et compteur D0 par HTTPS `POST` signé.
- `client/crypto.py`/`const.py` : clé publique intégrée et signature des requêtes.
- `client/mapping.py` : valeurs avec statuts `verified`, `derived` ou `hypothesis`.
- `coordinator.py` : polling, récupération des appareils, valeurs conservées 120 s, HEMS, intégration énergétique et reauthentification.
- `sensor.py`/`entity.py` : entités capteur et identifiants uniques stables.
- `diagnostics.py` : diagnostic avec données sensibles masquées.
- Aucun client MQTT, broker, topic, publication ou contrôle d'appareil.

## Flux de données

```text
config/coordination -> login HTTPS -> appareils propres -> systèmes partagés
-> HEMS -> détail SolarFlow/D0 -> mapping -> coordinator -> entités
```

Une interrogation:

1. Se connecte si aucune session n'existe.
2. Lit les appareils propres.
3. Lit les systèmes domestiques partagés et fusionne par ID.
4. Récupère les appareils connus depuis le registre Home Assistant si la découverte les omet.
5. Lit les détails D0/SolarFlow, avec erreur isolée par appareil.
6. Lit les limites HEMS.
7. Intègre les énergies estimées de batterie/PV.
8. Conserve au plus 120 s les valeurs d'un appareil en échec de détail.

## Sessions et transport

- HTTPS uniquement, 30 s par requête.
- Base par défaut `https://app.zendure.tech/v2/`.
- Une URL régionale n'est utilisée que si elle commence par `https://`.
- 401 : une reconnexion puis une seule nouvelle interrogation.
- Deuxième rejet : reauthentification obligatoire.
- Aucun champ IoT legacy n'est utilisé.

## HEMS et HEMS désactivé

`hems/system/list` lit les 50 premiers systèmes. `hems/system/detail` fournit les limites de charge/décharge/courant.

Si la découverte HEMS omet un SolarFlow connu, le coordinateur retrouve son ID et son modèle dans le registre HA puis interroge directement `device/solarFlow/detail`. Le readback du 2027-01-01 a conservé 55/55 entités disponibles plus de 14 heures, avec HEMS 1200 W/800 W/63 A.

## Échecs

- Échec global du cloud : entités indisponibles, nouvel essai à l'intervalle normal.
- Échec partagé : appareils propres maintenus, cache partagé 3600 s, chemin partagé paussé 600 s.
- Échec du détail d'un appareil : valeurs conservées au plus 120 s.
- HEMS en échec : limites conservées au plus 120 s, D0/SolarFlow indépendants.
- Données d'énergie stockées invalides : remise à zéro des totaux avec avertissement.

## Qualité

CI : Ruff, format, pytest, release-consistency, couverture intégration/client, MyPy, Hassfest, HACS et CodeQL. Minimum : 224 tests + 5 sous-tests, couverture >=95 %, aucune fuite de credential.

## Options rejetées

- Transport MQTT supprimé.
- Écriture, contrôle D0, contrôle SolarFlow et arbitrage HEMS hors du périmètre.
- Aucun surimpression live : l'interrogation HTTP est la source complète.

Voir [LESSONS_LEARNED.fr.md](LESSONS_LEARNED.fr.md), [API.fr.md](API.fr.md) et [entity-catalog.fr.md](entity-catalog.fr.md).
