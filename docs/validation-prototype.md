# Validation réelle du prototype

Essais réalisés le 27 décembre 2026 sous Windows, Python 3.14.5, Hermes Agent 1.1.1 (commit 4f198968), OMH 7.0.0 (build a5254beb), avec une instance OmniRoute Docker existante. Les fixtures ne contiennent que des données synthétiques. Les preuves détaillées et les sessions sont conservées localement dans `.prototype/` et ne sont pas publiées.

| Parcours | Résultat observé |
| --- | --- |
| Authentification du routeur | `/v1/models` répond avec la clé locale ; `balanced-free` est exposé. |
| Profil OMH dédié | Diagnostic : 70/70 contrôles réussis, zéro blocage, cinq avertissements facultatifs. |
| Analyse CSV réelle | Huit appels d’outils, rapport Markdown et JSON créés ; total 230, hardware 150, software 80, trois lignes. Vérification indépendante réussie. Durée initiale 95,13 s. |
| Développement depuis l’interface | Module convert.py, tests unittest et README créés. Trois tests du programme passent, puis six assertions indépendantes passent. Durée 76,21 s. |
| Reprise Hermes | Même session et même espace de travail ; inspection des fichiers existants et nouvelle validation réussie en 37,97 s. |
| Interface bureau/mobile | Soumission via formulaire Chromium, liens de livrables visibles, captures 1280 px et 390 px, aucun débordement horizontal. |
| Téléchargement | Contenu téléchargé identique à l’empreinte SHA-256 du manifeste. |
| API locale | Cinq tests HTTP passent : page applicative, téléchargement, rejet d’un POST sans jeton, rejet de Host inconnu, rejet de traversée de chemins. |
| Redémarrage | Les tâches terminées et les livrables sont relus après redémarrage du serveur. |
| Annulation réelle | Nouvelle session modèle lancée par l’API ; interruption native Hermes confirmée ; tâche enregistrée comme cancelled. |

## Reproduction

Après le setup décrit dans [le guide](prototype.md) :

```powershell
py -3 workstation.py doctor
py -3 workstation.py demo
# Lancer le serveur dans un autre terminal :
py -3 workstation.py serve
py -3 -m unittest discover -s tests -p test_http_boundaries.py -v
```

Les essais suivants nécessitent un vrai accès modèle et consomment le quota de votre routeur :

```powershell
# Dépendance facultative de test, pas de dépendance de l'application :
py -3 -m pip install playwright
py -3 -m playwright install chromium
py -3 tests/smoke_prototype.py
py -3 tests/smoke_lifecycle.py
```

Ces observations valident ce prototype sur ce poste. Elles ne démontrent ni tous les scénarios B1–B20 ni une installation Linux propre, ni les quotas, ni un basculement fournisseur, ni une délégation enfant réelle. Les fonctions non éprouvées ne sont pas marquées terminées dans les milestones.

## Interface officielle et délégation native

La validation suivante concerne le passage à l’application officielle Windows, le même jour :

- Hermes Desktop démarré avec `hermes -p workstation desktop --skip-build`, connexion du profil confirmée dans `desktop.log` (`renderer.ready` et `primary=local/workstation`). Un raccourci Bureau **Hermes OMH** ouvre ce profil.
- Le renderer officiel Webapp a aussi été construit avec succès. Aucun test de formulaire navigateur n’est revendiqué : l’utilisateur a demandé de faire la vérification depuis le terminal.
- Un démarrage frais a révélé que le combo `balanced-free` annonce 2,048 tokens, sous le minimum 64K d’Hermes. Le profil a été basculé sur la route gratuite déjà exposée `kc/nvidia/nemotron-3.5-lightning:free` (contexte annoncé : 1,000,000). La configuration antérieure est sauvegardée localement. Les gardes de contexte restent actives.
- `tests/smoke_official_gateway.py` a exécuté une tâche sur le gateway officiel partagé par Desktop : `skill_view` a chargé `omh-routing`, `delegate_task` a créé un worker qui a réellement lu le CSV, puis le parent a écrit et relu les deux livrables.
- Résultat indépendant : total 230, trois lignes, hardware 150, software 80. Durée 94,32 s ; sept appels d’outils visibles au niveau parent. Les logs confirment la même URL OmniRoute et le même modèle pour le parent et le worker.
- Le diagnostic OMH reste réussi (70 contrôles, zéro blocage). OmniRoute et Redis demeurent dans leurs conteneurs existants ; aucune migration ni suppression Docker n’a été faite.

Cette validation étend la couverture précédente à la délégation native. Elle ne prétend toujours pas terminer tous les benchmarks ou une installation multiplateforme propre.

## Framework OMH et application Omher

Omher 1.3.10 est installé depuis l’exécutable Windows officiel, dont le SHA-256 correspond à la fois au digest de l’asset publié et au fichier SHA256SUMS de la release. Le framework OMH reste enregistré dans le profil `workstation`. Les deux composants sont requis par [le périmètre du projet](required-deliverables.md) et le [suivi #65](https://github.com/mrchat345/bug-free-sniffle/issues/65).

L’application Omher et son bridge Python ont été lancés avec le runtime Hermes existant ; un raccourci distinct « Omher - Oh My Hermes » est créé. Le launcher utilise le Python PM dont les imports nécessaires au bridge sont vérifiés, sans modifier les dépendances du runtime.

`tests/smoke_omher_bridge.py` a ensuite testé le **bridge installé réel** avec son propre jeton en mémoire et un dossier synthétique dédié :

- Version 1.3.10, bridge `real`, bot `workstation`, modèle `kc/nvidia/nemotron-3.5-lightning:free`.
- Skill OMH `omh-routing` découvert ; tâche soumise par `chat.send` avec appels d’outils observés.
- JSON et rapport Markdown créés puis contrôlés indépendamment : total 230, trois lignes, hardware 150 et software 80.
- Session sauvegardée et rattachée par `folder.resume` avec historique présent et aucune nouvelle soumission.
- Durée : 38,32 s ; événements de début/fin de tour, skills et outils observés.

Le test ne lit pas le jeton du processus graphique et ne revendique pas une interaction automatisée avec la fenêtre Omher. Les vues de tâches et la validation visuelle exhaustive restent à vérifier avant clôture de #65. Le routeur Docker existant est conservé.
