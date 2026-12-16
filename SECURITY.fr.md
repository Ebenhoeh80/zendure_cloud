# Politique de sécurité

> English primary version: [SECURITY.md](SECURITY.md) · Deutsche Fassung: [SECURITY.de.md](SECURITY.de.md) · Version française: [SECURITY.fr.md](SECURITY.fr.md) · Versión en español: [SECURITY.es.md](SECURITY.es.md)

Cette politique s'applique à ce dépôt.

## Versions prises en charge

Seule la **dernière version publiée** reçoit des corrections de sécurité. Mettez d'abord à jour et vérifiez si le problème persiste.

## Signaler une vulnérabilité

1. **N'ouvrez pas d'issue publique.**
2. Ouvrez l'onglet **Security** du dépôt et choisissez **Report a vulnerability** (signalement privé de vulnérabilités sur GitHub).
3. Décrivez ce que vous avez trouvé, comment le reproduire, quelle version est concernée et quelles en sont les conséquences.

Je travaille sur ce projet pendant mon temps libre et je réponds au mieux de mes possibilités, généralement sous quelques jours. Je collaborerai avec vous à une divulgation coordonnée et je vous en attribuerai le mérite si vous le souhaitez.

## Ce qui est couvert

- Le code de l'intégration dans `custom_components/zendure_cloud` et son ZIP de version.
- La manière dont l'intégration stocke, journalise et transmet le mot de passe du compte, les tokens et la clé publique de l'application.

Hors du périmètre : les vulnérabilités du service cloud du fabricant, du firmware des appareils ou de Home Assistant lui-même. Veuillez les signaler au fabricant ou au projet concerné.

## Remarques concernant cette intégration

- Le mot de passe du compte est stocké dans la configuration de Home Assistant. La clé RSA publique de l'application est intégrée au code et au ZIP publié ; c'est une donnée publique du protocole, pas un identifiant de compte. Protégez l'accès à votre configuration Home Assistant et à vos sauvegardes, qui contiennent le mot de passe.
- Les mots de passe, tokens, données de compte et identifiants d'appareil ne doivent jamais apparaître dans les journaux ni dans les diagnostics. Le téléchargement des diagnostics les masque. Si vous en trouvez un qui ne l'est pas, c'est une vulnérabilité : veuillez le signaler en privé.
- La connexion MQTT live utilise par défaut le TCP clair sur le port 1883. Le mode TLS facultatif du port 8883 exécute un preflight hôte/chaîne et exige que Paho vérifie une chaîne de certificats signée par la RootCA EMQ Zendure épinglée. Le certificat privé n'a pas de SAN DNS public ; la vérification publique du nom d'hôte est donc désactivée après le preflight séparé. TCP clair ne protège pas les identifiants du broker. TLS vérifié protège leur transport et lie la chaîne du broker à la RootCA épinglée. Le jeton de session reste utilisé comme ID client MQTT.
- La clé publique de l'application est publique par conception. Ne publiez pas les mots de passe, tokens de session ou du broker, données de compte ni identifiants d'appareil dans les issues ou les pull requests.
