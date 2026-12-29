# Maintenance du wiki

## Règles

- Garder le README court et lier les guides détaillés depuis [l’accueil](Home.md).
- Conserver les commandes et avertissements alignés entre les guides FR et EN.
- Distinguer capacités documentées, résultats testés et travaux prévus. Ajouter la version ou révision pour toute vérification.
- Lier les sources amont et vérifier les liens lors des changements.
- Ne jamais inclure de clés, de chemins personnels ou de journaux privés.

## Mettre à jour une page

1. Modifier le Markdown dans une branche.
2. Vérifier les liens et lancer `python -m unittest discover -s tests` depuis la racine.
3. Ouvrir une PR avec le motif et les pages affectées. Faire relire les changements de commandes.

## Changements amont

Consulter les notes de version de Hermes, OMH et OmniRoute. Reporter les versions évaluées et les incompatibilités constatées dans une issue liée à #64. Les mises à jour automatiques des actions GitHub passent par des PR à vérifier.

## Décisions

Utiliser le [modèle de décision](Decision-template.md) pour les choix durables. Le propriétaire doit encore choisir la licence du projet, voir #131.

[Accueil du wiki](Home.md)
