# Profils de ressources / Resource profiles

These are planning profiles. They are not native Hermes, OMH or OmniRoute configuration files. Translate settings into the syntax supported by your installed versions. Examples in `config/examples/` contain no credentials.

| Profile | Resources and route | Trade-off |
| --- | --- | --- |
| free-tier | Remote authorized free-tier route | Provider quotas and availability vary |
| local-limited | Local model that fits available RAM/VRAM | Test context length and tool calling before use |
| local-large | Larger local model if hardware permits | Measure memory, latency and power |
| coding | Route with validated tool calls and code tests | Verify changes with project tests |
| research | Route with search and source extraction | Verify citations and freshness |

Aucun profil ne garantit la qualité. Mesurez le succès sur les mêmes tâches, notez les versions et évitez les données sensibles sur une route distante. Aucun seuil matériel universel n’est supposé.

No profile guarantees quality. Record versions and results on the same tasks, and keep sensitive data off remote routes unless authorized.
