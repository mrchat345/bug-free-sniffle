# Test de conformité d'une route modèle / Model route probe

Après le démarrage du sandbox et la configuration d'un fournisseur dans OmniRoute, tester l'identifiant exact du modèle ou de l'alias sélectionné.

```sh
python scripts/probe_route.py --model "MODELE_A_REMPLACER"
```

Par défaut la sonde utilise `http://127.0.0.1:21129/v1`. Si vous avez changé le port, spécifiez `--base-url`. La clé API de votre instance de test est demandée sans écho (ou lue depuis `SANDBOX_ROUTE_KEY` en mode automatisé). N'ajoutez pas cette clé à Git.

Elle effectue au maximum trois requêtes réelles avec contenu synthétique, vérifie une réponse de chat, un appel d'outil JSON, puis le traitement du résultat fictif de cet outil. Aucun outil réel n'est exécuté. Elle s'arrête après authentification refusée, transport indisponible ou quota atteint. La sortie JSON contient l'identifiant demandé et éventuellement celui annoncé par la réponse, les durées et statuts; elle n'affiche ni clé ni corps de réponse. Vérifiez les identifiants avant de partager le rapport.

Les tests unitaires utilisent des réponses simulées. Une réussite de cette sonde ne démontre ni la qualité générale du modèle, ni la compatibilité de tous les outils, ni la récupération des flux streaming. Répéter pour les routes réellement utilisées par Hermes et OMH; compléter les essais de #87 et #88 avant une décision de routage.

English: run the same command for your chosen gateway alias after creating a sandbox API key. This is a small compatibility probe, not a complete benchmark.
