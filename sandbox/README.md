# Sandbox Docker Hermes + OMH + OmniRoute

Configuration expérimentale, indépendante de votre installation locale. Les écritures sur les fichiers restent dans le conteneur et ses volumes. Les services externes accessibles peuvent néanmoins être modifiés par les agents selon les autorisations accordées. Aucun dossier personnel, socket Docker ou configuration existante n'est monté. Le réseau sortant reste disponible pour les routes de modèles autorisées.

## Prérequis

Docker Desktop (Windows, macOS) ou Docker Engine avec Compose v2 (Linux), Git et Python 3. Prévoir de l'espace disque pour les images, surtout la construction OmniRoute à partir du code source. Les versions candidates sont Hermes v1.1.1, OMH v7.0.0 et OmniRoute au commit `3c3c450f995387cbbc77bd7561e5d46ea4de9212`. Elles doivent être validées ensemble.

## Démarrer

Depuis la racine du dépôt :

```sh
python sandbox/init_env.py
cd sandbox
docker compose config --quiet
docker compose build hermes
docker compose up -d --build --wait omniroute
```

Sous Windows, remplacer `python` par `py -3` si nécessaire. Le script génère un nouveau mot de passe et des secrets dédiés dans `.env` et ne remplace jamais un fichier existant. Si un port est déjà pris, changer uniquement les ports `SANDBOX_DASHBOARD_PORT` et `SANDBOX_API_PORT` dans ce fichier.

1. Ouvrir http://127.0.0.1:21128 (port par défaut). Utiliser le mot de passe `SANDBOX_INITIAL_PASSWORD` de votre fichier local. Configurer les fournisseurs autorisés et générer une clé d'accès API pour **cette instance**. Ne pas réutiliser les comptes/services de production pour les tests d'écriture.
2. Depuis `sandbox/`, lancer `docker compose run --rm --no-deps hermes hermes setup`. Configurer un endpoint OpenAI-compatible à l'adresse interne `http://omniroute:20129/v1` avec la clé API de cette instance et un identifiant de modèle réellement configuré. Le wizard Hermes peut être différent selon la version.
3. Enregistrer OMH dans ce profil en exécutant les commandes ci-dessous. Le setup sans interaction n'impose pas un alias de modèle. Configurer ensuite les catégories OMH avec les alias réellement disponibles et vérifier parent/worker avant le benchmark.

```sh
docker compose run --rm --no-deps hermes omh setup --no-interactive --json
docker compose run --rm --no-deps hermes hermes doctor
docker compose run --rm --no-deps hermes omh doctor
docker compose run --rm --no-deps hermes sh -c "mkdir -p /opt/data/workspace"
docker compose run --rm --no-deps -w /opt/data/workspace hermes hermes chat
```

La variante OmniRoute `runner-base` ne comprend pas les composants CLI/navigateur des autres profils amont. Si un fournisseur l'exige, valider un profil séparé au lieu de monter ses outils ou identifiants depuis l'hôte.

## Isolation et persistance

| Composant | Données | Accès |
| --- | --- | --- |
| Hermes et OMH | volume `hermes-sandbox_hermes-data`, /opt/data | CLI dans le conteneur |
| OmniRoute | volume `hermes-sandbox_omniroute-data`, /app/data | Dashboard loopback 21128, API loopback 21129 |
| Redis | volume `hermes-sandbox_redis-data` | interne seulement |

`docker compose down` conserve les volumes. Sauvegarder les données du sandbox avant une mise à jour. `docker compose down --volumes` efface les données du sandbox et doit servir uniquement lorsqu'une réinitialisation est voulue. Ne pas utiliser `docker system prune --volumes` pour nettoyer ce projet.

## Tests et limites

`sh smoke.sh` (Linux, CI) vérifie les versions, l'enregistrement OMH et la persistance entre conteneurs. Ce test modifie uniquement le volume du sandbox. La CI tente le smoke Hermes/OMH et le démarrage du routeur via le workflow Sandbox checks. Aucun appel à un fournisseur réel n'est effectué en CI. La compatibilité sur Docker Desktop, le routage réel et les tâches du benchmark restent à valider.

Sources : [Hermes v1.1.1](https://github.com/NousResearch/hermes-agent/tree/v1.1.1), [OMH v7.0.0](https://github.com/rlaope/oh-my-hermes/tree/v7.0.0), [OmniRoute](https://github.com/ahmadkl/OmniRoute/tree/3c3c450f995387cbbc77bd7561e5d46ea4de9212).
