# Déploiement Docker

## Objectif

Faire fonctionner Hermes avec le plugin OMH et OmniRoute dans Docker Compose, avec des données persistantes et une configuration reproductible sur Windows (Docker Desktop) et Linux. Prévoir un mode où OmniRoute tourne déjà sur l’hôte. Ce document décrit un déploiement à réaliser et à valider.

## Base existante

- [Hermes](https://github.com/NousResearch/hermes-agent/blob/main/docker-compose.yml) fournit un Dockerfile et un fichier Compose. Préserver son entrypoint et ses mécanismes de démarrage.
- [OmniRoute](https://github.com/ahmadkl/OmniRoute/blob/main/docker-compose.yml) fournit un Dockerfile et des profils Compose. Choisir le profil selon les fournisseurs utilisés et vérifier ses volumes et options de sécurité.
- [OMH](https://github.com/rlaope/oh-my-hermes/blob/main/INSTALL_FOR_AGENTS.md) s’installe dans l’environnement de Hermes. Vérifier les versions et le mode d’enregistrement du plugin avant de construire une image dérivée.

## Architecture proposée

Deux services principaux, Hermes avec OMH et OmniRoute, reliés par un réseau Compose privé. Les modèles gratuits restent chez les fournisseurs distants autorisés. Un profil facultatif peut utiliser un OmniRoute déjà installé sur l’hôte. Les navigateurs, OCR et outils bureautiques sont ajoutés selon les tâches validées.

## Étapes

1. Épingler des versions ou commits compatibles. Vérifier les images disponibles, les architectures CPU et les conditions d’utilisation.
2. Construire une image Hermes dérivée installant OMH dans le bon environnement Python/CLI. Enregistrer le plugin sans modifier les profils existants. Tester hermes doctor et omh doctor.
3. Créer compose.yaml et un fichier .env.example sans secrets. Configurer l’URL du fournisseur via le nom du service et le port interne. Pour l’hôte Windows/macOS, tester host.docker.internal. Documenter le cas Linux avec host-gateway si nécessaire.
4. Monter des volumes persistants pour Hermes, OMH, OmniRoute et les tâches. Vérifier UID/GID et accès sur Linux. Conserver les secrets hors Git et utiliser des fichiers de secrets ou variables protégées.
5. Restreindre les ports exposés à 127.0.0.1 si un accès hôte est nécessaire. Activer l’authentification des interfaces, éviter le socket Docker et les privilèges étendus. Ne pas exposer de clés dans les logs.
6. Ajouter des contrôles de santé et des délais de démarrage. Tester une requête de modèle et un appel d’outil depuis Hermes, avec une route OMH réellement reliée à OmniRoute.
7. Tester arrêt, redémarrage, mise à jour et restauration des volumes. Confirmer qu’une tâche reprise ne répète aucune action externe confirmée.
8. Documenter les commandes Windows et Linux. Tester docker compose config, build, up, logs et down dans une installation propre. Tester les limites de mémoire et CPU.
9. Ajouter des profils optionnels pour navigateur et outils de documents si nécessaire. Garder le modèle local ou GPU facultatif et documenter ses prérequis.

## Critères d’acceptation

- Une installation propre démarre avec des versions épinglées et des instructions reproductibles.
- OMH est visible depuis Hermes et un worker peut utiliser le modèle prévu.
- Les données persistent après recréation des conteneurs.
- Les interfaces ne sont pas exposées publiquement par défaut.
- Une panne d’OmniRoute produit une erreur lisible et respecte les budgets de reprise.
- Les tests Windows et Linux sont documentés séparément, avec les limites observées.

Une première image dérivée, un Compose isolé, un générateur de secrets et des tests CI sont disponibles dans [sandbox/](../sandbox/README.md). Les versions et les commandes doivent encore être validées en conditions réelles, ainsi que les profils de fournisseurs nécessaires. Le plan ci-dessus reste le suivi de ces validations.
