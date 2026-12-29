# Community benchmark results / Résultats communautaires

Use the [20-task checklist](../README.md#benchmark-20-everyday-tasks). Copy [the synthetic example](../benchmarks/results/example.json), replace metadata and record each task once. The example contains no real measurements.

- Use `pass` only when acceptance was independently verified, `fail` for a failed check, `blocked` for a blocked task, and `not_run` for untested tasks.
- Record human and machine seconds separately when measured. Use null for unknown values. Report model route identifiers only when safe to share.
- Record versions and hardware without names, paths, credentials or conversation content. Review the file before submitting a PR.
- Validate with `python scripts/validate_benchmark.py benchmarks/results/example.json`. A valid format does not establish that the results are true.
- Compare equivalent inputs, versions and budgets. Report failed and unrun tasks alongside successes.

Pour contribuer, copiez l’exemple synthétique, renseignez les résultats vérifiés et lancez le validateur. Les champs inconnus restent à null. Ne publiez aucune donnée privée. Une validation de format ne garantit pas la qualité des mesures.
