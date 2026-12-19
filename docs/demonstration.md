# Démonstration sur GitHub

Les deux PR de démonstration sont ouvertes en brouillon. Le rapport de chacune est accessible depuis la conversation de la PR.

| Scénario | Résultat observé | Preuve |
|---|---|---|
| Baseline | Logistic Regression versionnée, F1 validation 0,9639. Le workflow corrigé de `main` passe. | [Exécution de main](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/runs/50086369543) |
| Expérience acceptée | 50 arbres, profondeur 5, scission 5. F1 validation 0,9524, F1 test 0,9500 et gate PASS. | [PR 3 et commentaire CML](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/pull/3#issuecomment-7872538606) |
| Expérience dégradée | La grille à profondeur 1 sélectionne 200 arbres. F1 validation 0,9114. Delta −0,0525 et gate FAIL après publication. | [PR 4 et commentaire CML](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/pull/4#issuecomment-7872527813) · [Workflow](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/runs/50523984107) |
| Matrice complète | 18 jobs de validation terminés, agrégation CSV et JSON, figures publiées par CML. | [Exécution complète](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/runs/50523970128) |
| Reproductibilité Docker | 30 tests en conteneur. Cinq scores identiques sur chacune des deux partitions. | [Exécution de main et artefact Docker](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/runs/50086369543#artifacts) |

Utiliser l’onglet **Conversation** pour voir le commentaire et l’onglet **Checks** pour le verdict. Dans Actions, la section **Artifacts** donne accès au rapport, aux résultats de chaque configuration ainsi qu’aux traces de tests et Docker.

## Captures vérifiées

- [Graphe GitHub Actions après succès sur main](figures/workflow-main.jpg)
- [Extrait du rapport CML PASS](figures/cml-pass.jpg)
- [Heatmap affichée dans le commentaire de PR](figures/cml-matrix.jpg)
- [Extrait du rapport CML FAIL](figures/cml-regression.jpg)

[Guide oral de huit minutes et 48 questions](../presentation/guide-soutenance.md)


Le [lancement manuel en mode rapide](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/runs/50084096879) a également réussi. Sur chaque PR interne, CML publie le rapport dans la conversation avant le verdict final.
