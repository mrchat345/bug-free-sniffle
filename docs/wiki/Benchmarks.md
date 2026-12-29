# Benchmarks

Le [README](../../README.md#benchmark-20-everyday-tasks) définit les 20 tâches et leurs critères. Les [règles d’alignement](../end-to-end-alignment.md) relient les tâches du projet à ces scénarios.

## Soumettre des résultats

1. Copier [l’exemple synthétique](../../benchmarks/results/example.json).
2. Indiquer les versions et la route sans secret, puis renseigner les statuts réellement vérifiés. Conserver les tâches non exécutées.
3. Valider avec `python scripts/validate_benchmark.py chemin/rapport.json`.
4. Ouvrir une PR et décrire les conditions et limites des essais.

Pour vérifier une route avant les 20 tâches, utiliser la [sonde de conformité modèle](../route-probe.md).

Voir le [format communautaire](../community-benchmarks.md). La validation du format ne prouve pas la réussite des tâches. Ne pas comparer directement des essais réalisés avec des entrées ou budgets différents.

[Accueil du wiki](Home.md)
