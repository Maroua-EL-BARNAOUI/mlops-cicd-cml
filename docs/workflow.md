# Workflows GitHub Actions

| Fichier | Exécution | Contrôles |
|---|---|---|
| `cml.yml` | push sur main, pull request, lancement manuel | Plan, entraînements, agrégation, rapport, publication et contrôle final |
| `ci.yml` | Appel réutilisable | Ruff, qualité des données, pytest, XML et couverture |
| `docker.yml` | Appel réutilisable | Construction, tests en conteneur, entraînement et égalité des scores |

Sur `main`, le push déclenche le mode rapide. Une pull request exécute le même socle et reçoit le rapport CML lorsqu’elle provient du dépôt. Le label `ml-full` déclenche la grille complète dans la PR. Un lancement manuel avec `mode=full` publie les résultats dans le résumé et les artefacts. La branche de stockage des figures reste hors du filtre push.

Les échéances bornent chaque job. Le cache pip dépend des fichiers de contraintes. Le cache Buildx réutilise les couches de l’image de test. Le job Docker attend la sélection par la matrice et rejoue uniquement le gagnant dans le conteneur et sur l’hôte. Les artefacts ont un nom lié à l’exécution et sont gardés 30 jours. Le nom stable par expérience permet de conserver les artefacts des jobs réussis lors d’une relance partielle. L’agrégation vérifie les résultats attendus et le job final exige le succès de l’ensemble de la matrice.

Sur une PR ciblant `main`, la référence et les règles sont lues au SHA de la base. Le code et les tests sont exécutés sur le checkout de fusion de GitHub, tandis que le rapport affiche le SHA de la tête proposée. Les jobs de calcul ne reçoivent que des droits de lecture. La publication isolée télécharge les résultats et utilise un jeton limité à l’écriture des figures et du commentaire.

La configuration de la PR reste consultable jusqu’à sa clôture. La branche `cml-assets` contient les figures associées aux commentaires. [Audit et preuves](audit.md)
