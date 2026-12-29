# Démarrage rapide

Ce dépôt décrit une intégration de Hermes Agent, Oh My Hermes (OMH) et OmniRoute. La station complète reste planifiée. Utilisez les guides amont correspondant aux versions choisies.

## Explorer le dépôt

Installez Python 3 et Git, clonez le dépôt et placez-vous dans son dossier.

```sh
python scripts/find_skills.py --count
python scripts/find_skills.py research --limit 5
python -m unittest discover -s tests
```

Sous Windows, utilisez `py -3` à la place de `python` au besoin. Le catalogue contient des candidats, sans installation automatique.

## Préparer un profil de test

1. Suivez le [guide Hermes](https://hermesagent.com/docs/) pour votre système.
2. Suivez le [guide OMH](https://github.com/rlaope/oh-my-hermes/blob/main/docs/INSTALLATION.md). Lancez `omh doctor` si votre version le permet.
3. Suivez le [guide OmniRoute](https://github.com/ahmadkl/OmniRoute/blob/main/docs/guides/USER_GUIDE.md). Configurez un fournisseur autorisé et reliez Hermes au serveur selon les instructions amont. Gardez les identifiants hors de Git.
4. Notez versions, route du modèle et limites. Testez une tâche de lecture sans risque et vérifiez son résultat.
5. Utilisez le [benchmark de 20 tâches](../README.md#benchmark-20-everyday-tasks) comme liste manuelle tant que son automatisation reste à faire.

Consultez le [plan Docker](docker-deployment-plan.md), les [profils](profiles.md) et le [dépannage](troubleshooting.md). Le dépôt ne fournit pas encore de déploiement Compose validé prêt à l’emploi.

Pour tester en parallèle de votre installation locale, utilisez le [sandbox Docker expérimental](../sandbox/README.md), avec des données et identifiants séparés.
