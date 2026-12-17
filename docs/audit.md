# Audit de conformité P3

| Exigence officielle | Implémentation | Fichier | Preuve réelle | Statut |
|---|---|---|---|---|
| Git et GitHub | Historique technique, branche de référence et branches de démonstration | Dépôt Git | [PR 1](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/pull/1), [PR 2](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/pull/2) | Implémenté et validé |
| GitHub Actions | Orchestration et jobs réutilisables | `.github/workflows/` | [Contrôle sur main](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/runs/50083289637) | Implémenté et validé |
| Entraînement déclenché par les commits | Push sur main et synchronisation des PR | `.github/workflows/cml.yml` | [Push validé](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/runs/50083289637) | Implémenté et validé |
| Baseline reproductible | Régression logistique, seed, SHA et empreintes | `baseline/`, `src/reference.py` | Métriques versionnées, scores de référence affichés sur les PR | Implémenté et validé |
| Rapports automatiques CML | Commentaire actualisable avec figures publiques et SHA immuable | `.github/workflows/cml.yml`, `src/generate_report.py` | [Rapport accepté](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/pull/1#issuecomment-7810290352), [rapport rejeté](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/pull/2#issuecomment-7810256554) | Implémenté et validé |
| Métriques et figures | Cinq scores, deux temps et huit figures d’analyse | `src/evaluate.py`, `src/compare.py` | Rapports CML et artefacts de synthèse | Implémenté et validé |
| Comparaison avec une référence | Baseline approuvée sur main et deltas orientés | `src/compare.py` | Valeurs des deux partitions dans les rapports CML | Implémenté et validé |
| Matrice d’hyperparamètres | Modes rapide et complet, validation avant test | `src/aggregate_results.py`, `.github/workflows/cml.yml` | [Grille complète, 18 jobs](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/runs/50083319326) | Implémenté et validé |
| Docker | Build, utilisateur non-root, tests, entraînement et volume | `Dockerfile`, `.github/workflows/docker.yml` | Build et exécution locale, artefact de reproductibilité GitHub | Implémenté et validé |
| Tests, couverture et lint | 30 tests, 72 % combinés lignes et branches sur GitHub, Ruff et actionlint | `tests/`, `.github/workflows/ci.yml` | [Résumé des contrôles](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/runs/50083289637) | Implémenté et validé |
| Quality Gate | Seuils et contraintes, verdict appliqué après publication | `src/quality_gate.py`, `configs/quality_gate.yaml` | Gate PASS sur la PR 1 et FAIL sur la PR 2 après publication réussie | Implémenté et validé |
| Documentation du workflow et soutenance | Guides, diagrammes, rapport, slides et questions | `docs/`, `presentation/` | Livrables versionnés et scénarios GitHub liés | Implémenté et validé |
| Contrôle de branche obligatoire | Configuration documentée pour équipe administratrice | `docs/quality-gate.md` | Réglage du dépôt laissé à son administrateur | Implémenté mais non validé |
| Rapport pour les forks | Calcul en lecture et publication réservée aux PR internes | `.github/workflows/cml.yml` | Conditions et permissions vérifiées dans le workflow, parcours testé sur PR internes | Implémenté mais non validé |

## Cohérence des résultats

Pour la référence, F1 validation 0,9639 et F1 test 0,9500. Pour la grille complète, sélection de `rf-n50-d5-s5` avec F1 validation 0,9524 et F1 test 0,9500. Pour la régression, sélection de `rf-n200-d1-s5` avec F1 validation 0,9114. L’historique d’expériences compare uniquement les validations. Ces valeurs se retrouvent dans les résultats, le README, le rapport académique et les diapositives.

Lors de la première exécution, le gate a révélé une baisse F1 validation de −0,0241 pour les paramètres rapides initiaux. Le correctif a modifié les paramètres et conservé les seuils. Le lancement manuel a réussi. La relance ciblée du job de publication a conservé le même identifiant 7810256554 pour le commentaire de régression. Le premier essai CML a révélé un argument CLI non supporté. Le correctif a été poussé et les commentaires ont été vérifiés sur GitHub, images chargées dans le navigateur.

Les résultats de modèle restent expérimentaux. Le périmètre de vérification porte sur la CI, les artefacts et la revue GitHub.
