# OMH et Omher : les deux composants demandés

La cible est **le framework OMH et son application graphique Omher**, comme indiqué dans le [périmètre obligatoire](required-deliverables.md). Hermes Desktop standard et la Webapp Hermes restent des interfaces facultatives.

## Composants sur Windows

- Framework : OMH 7.0.0, révision `a5254bebd4941f220b0ab48f8fe612ed4e97849d`, plugin et skills dans le profil `workstation`.
- Visuel : Omher 1.3.10, distribution officielle `omher-v1.3.10` (`fd8ddafca4000ac8e3cbafcfc08610f1d5d9f7d0`).
- Runtime commun : Hermes Agent existant. Le bridge Omher utilise un Python géré par Hermes, dont les imports nécessaires sont vérifiés avant lancement.
- Modèles : OmniRoute externe déjà lancé dans Docker, route gratuite Nemotron du profil. Le programme n’installe ni ne remplace OmniRoute.

## Installation et lancement

Après configuration du profil Hermes/OMH :

```powershell
.\install-omher.ps1
.\install-omher-shortcut.ps1
.\start-omher.ps1
```

L’installateur utilisateur est téléchargé depuis GitHub Releases, vérifié contre son empreinte SHA-256 épinglée et `SHA256SUMS.txt`, puis exécuté selon la procédure silencieuse amont. L’installation est sous `%LOCALAPPDATA%\omher`. Le script ne demande pas d’installation administrateur.

`start-omher.ps1` sélectionne un Python dans les environnements déclarés par les facts PM de Hermes, vérifie ses imports, puis fournit `OMHER_HERMES_PYTHON`, `HERMES_HOME` et `OMH_HOME` à Omher. Les variables de l’appelant sont restaurées après le lancement. Les fichiers de diagnostic local restent dans `.prototype/` et ne sont pas publiés.

Raccourcis distincts : **Omher - Oh My Hermes** ouvre le visuel Omher ; **Hermes OMH** ouvre Hermes Desktop standard avec le même profil.

`start-workstation.ps1` ouvre maintenant Omher par défaut. Les autres surfaces restent explicites : `-Hermes`, `-Web` ou `-Prototype`.

## Validation depuis le terminal

```powershell
$runtime = Get-Content .prototype\omher-runtime.json -Raw | ConvertFrom-Json
& $runtime.python tests\smoke_omher_bridge.py
```

Le test lance sa propre instance du **bridge installé** et son propre jeton en mémoire, selon le protocole documenté. Il n’extrait pas le jeton ni l’état mémoire du processus de l’application. Il vérifie la découverte du bot `workstation`, les skills OMH, une tâche réelle, les fichiers attendus et le rattachement à la session enregistrée. Son dossier synthétique est dédié.

Ce test d’intégration valide l’adaptateur d’Omher, pas un clic automatisé dans sa fenêtre. Les essais visuels complets et les vues de tâches restent suivis dans [#65](https://github.com/mrchat345/bug-free-sniffle/issues/65) tant que leurs preuves manquent.

Sources : [Omher officiel](https://omher.app/), [release Windows 1.3.10](https://github.com/rlaope/oh-my-hermes/releases/tag/omher-v1.3.10), [protocole du bridge](https://github.com/rlaope/oh-my-hermes/blob/omher-v1.3.10/docs/omher/api.md).
