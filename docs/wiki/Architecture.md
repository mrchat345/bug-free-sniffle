# Architecture et responsabilités

## Composants

| Composant | Responsabilité |
| --- | --- |
| [Hermes Agent](https://github.com/NousResearch/hermes-agent) | Exécution des outils et sessions |
| [Oh My Hermes](https://github.com/rlaope/oh-my-hermes) | Workflows et orchestration au-dessus de Hermes |
| [OmniRoute](https://github.com/ahmadkl/OmniRoute) | Passerelle des modèles et routage |
| [Agent Master Skills](https://github.com/LeoYeAI/agent-master-skills) | Catalogue de candidats à examiner |
| Ce dépôt | Guides, exemples, tests et adaptations des écarts démontrés |

## Flux prévu

Une demande arrive dans Hermes et peut utiliser les workflows OMH. Les appels aux modèles passent par la route configurée dans OmniRoute. Les outils exécutent les actions autorisées. Les preuves des résultats servent à vérifier les critères du benchmark.

Les fonctionnalités disponibles dépendent des versions et de la configuration. Vérifier les fonctions amont avant de proposer une extension. Voir [l’audit de réutilisation](../upstream-reuse-audit.md).

[Accueil du wiki](Home.md)
