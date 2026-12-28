# Prototype fonctionnel

Le prototype lance de vraies tâches Hermes avec les workflows OMH, les appels d’outils natifs et un endpoint OmniRoute externe. Une interface locale présente la progression, les réponses et les fichiers téléchargeables. Hermes conserve les sessions ; la commande `resume` réutilise la même session. Aucune tâche interrompue n’est rejouée automatiquement.

## Premier démarrage

Installer Python 3.11+, Hermes Agent et OMH avec leurs installateurs officiels. Lancer votre propre OmniRoute, puis :

```powershell
py -3 -m pip install -r requirements.txt
# Réutiliser explicitement la configuration Hermes qui possède déjà l’accès au routeur :
py -3 workstation.py setup --hermes-config "$env:LOCALAPPDATA\hermes\config.yaml" --model kc/nvidia/nemotron-3.5-lightning:free
py -3 workstation.py doctor
py -3 workstation.py demo
.\start-workstation.ps1 -Prototype
```

Ouvrir http://127.0.0.1:8766. Pour une configuration sans Hermes préconfiguré :

```powershell
$env:OMNIROUTE_API_KEY = '<clé locale>'
py -3 workstation.py setup --base-url http://127.0.0.1:20128/v1 --model kc/nvidia/nemotron-3.5-lightning:free
```

Le modèle doit être réellement annoncé par `/v1/models`, avec au moins 64K de contexte lorsqu'une limite est annoncée. Choisir votre propre modèle autorisé si cette route n’existe pas. Sur l’instance testée, le combo `balanced-free` annonce maintenant 2K et ne convient plus à un nouveau démarrage Hermes ; la route gratuite directe Nemotron annonce un million de tokens. Une liste de modèles ne prouve pas à elle seule que tous les fournisseurs sont autorisés ou disponibles.

## Utilisation

Le bouton d’analyse CSV exécute une tâche réelle : lecture de trois lignes de ventes, calcul, création d’un JSON et d’un rapport Markdown, puis comparaison indépendante aux totaux attendus (230, dont 150 hardware et 80 software). Les événements doivent inclure de vrais appels d’outils avant que la démonstration soit marquée vérifiée.

Pour une demande libre :

```powershell
py -3 workstation.py run 'Crée un programme Python de conversion Celsius/Fahrenheit dans outputs/, teste-le puis rédige un guide.'
py -3 workstation.py resume <identifiant-de-tâche>
```

Le dossier `.prototype/runs/<id>/workspace/` contient les entrées et sorties ; `answer.md`, `status.json` et `events.jsonl` conservent réponse, résultats, durée, tokens et session. La reprise inspecte les fichiers existants et réutilise la session Hermes. Elle reste une décision explicite de l’utilisateur : elle ne garantit pas l’idempotence d’une action externe.

Le bouton d’arrêt utilise l’interruption native Hermes. Si cette interruption n’est pas confirmée, l’état reste « interrompue » plutôt que de prétendre que l’exécution est arrêtée.

## Données locales et limites

Le profil `.prototype/profiles/workstation/` et le store `.prototype/omh/` sont dédiés au prototype. Pour que la passerelle Hermes possède l’accès au modèle, la clé est copiée dans le fichier de configuration local ignoré par Git. Les journaux remplacent cette clé par `[REDACTED]` ; les prompts, sorties et autres données ne sont pas anonymisés. Garder `.prototype/` privé et renouveler l’installation après rotation de la clé.

L’interface écoute uniquement sur 127.0.0.1 et protège les écritures avec un jeton par démarrage, une vérification d’origine et de Host. Les outils exécutent des commandes avec les droits du compte utilisateur : le dossier dédié n’est pas un conteneur de sécurité. Les commandes sensibles conservent la politique d’approbation Hermes. Pas de nouveau routeur, d’image OmniRoute ni de montage du socket Docker.

Cette version valide un chemin de travail local et ne prétend pas couvrir les vingt benchmarks, toutes les intégrations cloud ou les formats Office. Le moteur de modèles, d’outils, de mémoire et de délégation reste celui de Hermes/OMH.
