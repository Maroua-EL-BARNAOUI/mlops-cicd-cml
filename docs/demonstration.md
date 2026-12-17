# Démonstration sur GitHub

Les deux PR de démonstration sont ouvertes en brouillon. Le rapport de chacune est accessible depuis la conversation de la PR.

| Scénario | Résultat observé | Preuve |
|---|---|---|
| Baseline | Logistic Regression versionnée, F1 validation 0,9639. Le workflow corrigé de `main` passe. | [Exécution de main](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/runs/50083289637) |
| Expérience acceptée | 50 arbres, profondeur 5, scission 5. F1 validation 0,9524, F1 test 0,9500 et gate PASS. | [PR 1 et commentaire CML](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/pull/1#issuecomment-7810290352) |
| Expérience dégradée | La grille à profondeur 1 sélectionne 200 arbres. F1 validation 0,9114. Delta −0,0525 et gate FAIL après publication. | [PR 2 et commentaire CML](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/pull/2#issuecomment-7810256554) · [Workflow](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/runs/50083342979) |
| Matrice complète | 18 jobs de validation terminés, agrégation CSV et JSON, figures publiées par CML. | [Exécution complète](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/runs/50083319326) |
| Reproductibilité Docker | 30 tests en conteneur. Cinq scores identiques sur chacune des deux partitions. | [Exécution de main et artefact Docker](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/runs/50083289637#artifacts) |

Utiliser l’onglet **Conversation** pour voir le commentaire et l’onglet **Checks** pour le verdict. Dans Actions, la section **Artifacts** donne accès au rapport, aux résultats de chaque configuration ainsi qu’aux traces de tests et Docker.

## Captures vérifiées

- [Graphe GitHub Actions après succès sur main](figures/workflow-main.jpg)
- [Extrait du rapport CML PASS](figures/cml-pass.jpg)
- [Heatmap affichée dans le commentaire de PR](figures/cml-matrix.jpg)
- [Extrait du rapport CML FAIL](figures/cml-regression.jpg)

[Guide oral de huit minutes et 48 questions](../presentation/guide-soutenance.md)


Le [lancement manuel en mode rapide](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/runs/50084096879) a également réussi. La relance ciblée du job CML de la PR 2 a mis à jour le commentaire existant avec le même identifiant 7810256554.
