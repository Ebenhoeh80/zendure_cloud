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
- La connexion MQTT en direct utilise par défaut le TCP en clair sur le port 1883. En 0.12.0, un mode TLS facultatif existe sur le port 8883, mais la vérification du certificat n'est pas établie. Le mode TLS chiffre alors le transport sans vérification du certificat. Il n'a pas été vérifié si le broker propose TLS. Le mot de passe du broker et le token de session circulent donc non chiffrés sur le réseau, et le token sert d'identifiant client MQTT (client ID). Quiconque peut lire le trafic entre votre hôte Home Assistant et le broker peut lire les deux. Le fait que l'intégration puisse corriger cela dépend de la question de savoir si le broker propose TLS.
- La clé publique de l'application est publique par conception. Ne publiez pas les mots de passe, tokens de session ou du broker, données de compte ni identifiants d'appareil dans les issues ou les pull requests.
