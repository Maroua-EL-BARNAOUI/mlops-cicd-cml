# Plan de réalisation

Le dépôt officiel a été cloné vide. La réalisation suit quatre étapes. Stabiliser le protocole et versionner sa référence, vérifier la chaîne CI et Docker, exécuter les deux PR et la matrice complète, puis produire les supports avec les preuves recueillies.

| Exigence | Choix | Critère de validation |
|---|---|---|
| Entraînement par commit | GitHub Actions sur main et sur les PR | Exécution liée au SHA proposé |
| Comparaison équitable | Split stratifié figé, métriques et empreintes versionnées | Le gate rejette un protocole différent |
| Matrice | Trois axes et deux modes | Le collecteur vérifie l'ensemble exact des identifiants |
| CML | Commentaire à marqueur stable et stockage public versionné | Un commentaire réel et ses images sont accessibles |
| Docker | Image Python non-root et volume de sortie | Test et entraînement en conteneur, scores comparés |
| Gouvernance | Publication avant le contrôle bloquant | Une PR passe et une PR échoue avec rapport visible |

Risques pris en compte. Le test doit rester hors de la sélection. La PR doit comparer ses résultats à une référence approuvée. Les forks gardent un jeton en lecture. Le serveur d'images historique de CML refuse les nouveaux dépôts, il faut donc héberger les images sur un support accessible au proxy GitHub. Les durées varient selon le matériel.
