# Zendure Cloud (lecture seule)

> English primary version: [English](info.md) · Deutsche Fassung: [Deutsch](info.de.md) · Version française: **Français** · Versión en español: [Español](info.es.md)

Intégration Home Assistant en lecture seule pour les appareils Zendure de votre compte Zendure. Elle utilise le même service cloud que l'application Zendure. Statut : 1.0.0 stable en lecture seule; l'interface cloud n'est pas documentée officiellement. Non affiliée à Zendure.

## Fonctions

- **Smart Meter D0 :** puissance totale, puissance par phase, énergie totale et injection, énergie du jour.
- **SolarFlow 800 Pro2 :** état de charge et limites de la batterie, température de la batterie, limite de sortie, puissance maximale de l'onduleur.
- **Appareils propres et partagés :** les appareils partagés avec votre compte (accès invité ou accès famille via le système domestique) sont aussi trouvés. Un compte invité fonctionne lorsque le système lui est partagé.
- **Valeurs en direct :** le broker MQTT du cloud Zendure fournit les valeurs en direct du Smart Meter et du SolarFlow, entre les interrogations (60 secondes par défaut). L'intégration ne fait que les lire.
- Les valeurs non confirmées (hypothèses) sont créées, mais désactivées par défaut. Chaque capteur possède un attribut `evidence_status` (`verified`, `derived` ou `hypothesis`).

## Configuration

1. Paramètres, Appareils et services, **Ajouter une intégration**, rechercher « Zendure Cloud (read-only) ».
2. Saisissez le compte, le mot de passe et la clé publique de l'application Zendure. La clé n'est pas incluse dans ce projet ; vous devez vous la procurer vous-même.
3. Facultatif : modifiez l'intervalle d'interrogation dans Paramètres > Appareils et services > Zendure Cloud (read-only) > Configurer. Valeur par défaut : 60 secondes ; plage de 10 à 300 secondes. Des intervalles plus courts envoient davantage de requêtes au cloud.

## Limites

- Lecture seule : l'intégration ne peut pas modifier les réglages ni commander les appareils.
- Une session active par compte : dans nos tests, la connexion ici a déconnecté l'application Zendure.
- Zendure ne documente pas cette API cloud. Elle peut changer sans préavis, et l'intégration cesse alors de fonctionner.
- Les valeurs ne sont pas étalonnées. Ne les utilisez pas pour la facturation.
- Sécurité : le mot de passe du compte et la clé publique de l'application sont stockés en clair dans l'entrée de configuration de Home Assistant.
- Sécurité : la connexion MQTT en direct est un TCP simple sur le port 1883, sans TLS. Le mot de passe du broker et le jeton de session transitent non chiffrés. Le jeton de session sert d'ID client MQTT.

Documentation complète, dépannage et risques : [README](https://github.com/Ebenhoeh80/zendure_cloud/blob/main/README.fr.md).
