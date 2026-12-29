# Dépannage / Troubleshooting

1. Vérifiez les guides amont et les versions installées. Utilisez `omh doctor` si disponible.
2. Vérifiez le routage avec une demande de lecture sans données privées. Un quota épuisé peut nécessiter d’attendre ou de choisir une autre route autorisée.
3. Lancez `python scripts/diagnostic_report.py` pour produire un rapport minimal local. Sous Windows, utilisez `py -3` au besoin.
4. Relisez le rapport avant de le partager. Il indique les commandes présentes sur le PATH, sans les exécuter. Ajoutez séparément les versions amont et un exemple synthétique si nécessaire.

Check upstream versions and routing with a harmless read-only request. The diagnostic script collects only platform family, Python version and executable presence. It does not read environment variables, credentials, logs or conversations. Review any information you add before sharing.
