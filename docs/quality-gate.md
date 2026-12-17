# ML Quality Gate

| Règle | Justification |
|---|---|
| F1 de validation ≥ 0,90 | Plancher absolu cohérent avec le F1 de référence de 0,9639 |
| ROC-AUC de validation ≥ 0,90 | Plancher complémentaire pour la qualité du classement |
| Baisse de F1 de validation ≤ 0,02 | Tolérance de projet autour d’une référence fonctionnelle |
| Mesures présentes, finies et dans leur domaine | Exclut les résultats incomplets et les valeurs invalides |
| Données, partition, conventions et versions équivalentes | Donne un sens à la comparaison |

Le test final est requis et ses valeurs sont validées. Les seuils de performance s’appliquent à la validation. Les temps restent informatifs. La tolérance absolue de 10⁻¹² sur le delta F1 stabilise le cas limite numérique.

```mermaid
flowchart TD
    A[Artefacts et baseline] --> B{Protocole et métriques valides}
    B -->|Oui| C{Seuils validation respectés}
    B -->|Non| F[FAIL et raisons]
    C -->|Oui| P[PASS]
    C -->|Non| F
    F --> R[Publier le rapport]
    P --> R
    R --> G[Appliquer le statut GitHub]
```

Une protection de branche peut rendre le check **ML Quality Gate** obligatoire sur `main`. Dans GitHub, créer une règle de branche ou un ruleset ciblant `main`, activer *Require status checks to pass*, puis sélectionner le check issu d’une exécution récente. Les paramètres sont à administrer selon la politique du dépôt. [Règles de protection GitHub](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
