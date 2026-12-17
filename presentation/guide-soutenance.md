# Guide de soutenance

## Ouverture orale

« Une modification de code peut changer à la fois le logiciel et la qualité d’un modèle. Ce projet organise ces deux vérifications dans GitHub Actions. Une proposition de changement entraîne plusieurs forêts, sélectionne une configuration sur validation et publie les résultats dans la pull request. Le projet utilise une régression logistique versionnée pour décider si la variation de performance reste acceptable. »

## Présenter l’architecture et les choix

Suivre le cycle commit, push, pull request, tests et Docker, matrice, agrégation, CML, puis Quality Gate. Montrer que les jobs de matrice et la référence utilisent la même partition. Expliquer que la pipeline Logistic Regression ajuste son scaler sur train et que le test ne sert qu’au résultat final. Indiquer que l’évaluation de démonstration utilise un dataset embarqué et la classe maligne codée 1.

## Démonstration en huit minutes

| Temps | Action | Commentaire oral |
|---|---|---|
| 0:00–0:45 | Ouvrir `baseline/metrics.json` et la configuration | Relever F1 validation 0,9639 et décrire la graine 42. |
| 0:45–1:30 | Suivre un commit dans GitHub Actions | Identifier les jobs logiciel, Docker, plan et validation. |
| 1:30–3:00 | Ouvrir la PR de configuration retenue | Chercher le commentaire CML, le tableau de delta et les figures. Comparer F1 et ROC-AUC. |
| 3:00–4:30 | Ouvrir la PR de régression | Montrer le contraste entre F1 absolu et baisse par rapport à la baseline. |
| 4:30–5:55 | Ouvrir la matrice complète et l’historique | Pointer les 18 configurations, le tri et la heatmap. |
| 5:55–7:00 | Ouvrir l’artefact Docker | Examiner le résultat exporté par volume et la comparaison hôte/conteneur. |
| 7:00–8:00 | Conclure devant le résumé GitHub | Revenir au gain de traçabilité et aux limites du petit test. |

Garder les cinq pages ou artefacts ouverts à l’avance. Les liens vérifiés et les résultats de secours locaux figurent dans le [guide de démonstration](../docs/demonstration.md).

## Conclusion orale

« Le résultat principal est un flux de revue reproductible. La meilleure forêt sur validation obtient 0,9524 de F1 et passe le seuil relatif. Sur le test, les deux modèles atteignent 0,9500. Pour la configuration dégradée, le F1 de validation reste au-dessus de 0,90, tandis que le delta dépasse la baisse maximale autorisée. Le contrôle signale donc une régression que le seul seuil absolu aurait laissée passer. »

## Questions et réponses

1. **À quoi sert le SHA du commit ?** Il rattache chaque résultat à une révision précise. Celui du candidat est stocké dans `result.json` et affiché dans le rapport.
2. **Quelle différence entre commit et push ?** Le commit enregistre une révision dans Git. Le push l’envoie au dépôt distant, où GitHub Actions reçoit l’événement.
3. **Pourquoi laisser les PR ouvertes ?** Elles contiennent l’historique de revue, le rapport CML et le résultat des checks nécessaires à la soutenance.
4. **Pourquoi comparer à la base de la PR ?** Le SHA de la base permet de lire la référence et les seuils déjà versionnés sur `main`.
5. **Qu’apporte CI à ce projet ?** Elle automatise la vérification du code, des données, des modèles et de leurs sorties après une modification.
6. **Quelle forme de CD le projet met-il en œuvre ?** La chaîne livre des artefacts et des rapports à inspecter. Elle ne comporte aucune mise en production.
7. **Qu’ajoute MLOps à DevOps ?** Le suivi des données, des partitions, des modèles, de leurs scores et de la stabilité de leurs expériences.
8. **Quel est le rôle de GitHub Actions ?** Orchestrer les jobs, les permissions, leur concurrence et le transfert des artefacts.
9. **Pourquoi un workflow principal et deux réutilisables ?** Le principal gère les événements et la matrice. Les réutilisables définissent des contrôles autonomes pour Python et Docker.
10. **Quels événements déclenchent le pipeline ?** Push sur `main`, événements de pull request et lancement manuel.
11. **Comment limiter les doublons ?** Les pushes de branches passent par les événements de PR et une clé de concurrence annule les exécutions obsolètes.
12. **Que fait CML ?** Il crée ou met à jour un commentaire de pull request à partir d’un rapport Markdown.
13. **Comment reconnaît-il un commentaire existant ?** Le rapport utilise un marqueur stable, passé à `cml comment update`.
14. **Où sont hébergées les figures ?** Sur `cml-assets`. L’URL de chaque figure utilise le SHA du commit d’images.
15. **Pourquoi utiliser `--publish=false` ?** Les images sont déjà hébergées. CML doit conserver leurs URL dans le Markdown.
16. **Que reçoit un événement sans pull request ?** Le résumé GitHub Actions et les artefacts d’exécution.
17. **Quel est l’intérêt de Docker ?** Il fixe une base d’exécution et les versions de bibliothèques, et reproduit l’entraînement dans un environnement isolé.
18. **Comment récupérer le modèle Docker ?** Monter un répertoire hôte sur `/outputs` puis lire le fichier `model.joblib` sur l’hôte.
19. **Pourquoi un utilisateur non-root ?** Les scripts d’entraînement n’ont besoin que d’écrire dans la sortie prévue.
20. **Pourquoi deux cibles Docker ?** La cible de test embarque pytest. La cible d’entraînement embarque les dépendances de calcul.
21. **Que compare la vérification Docker ?** La configuration, les partitions et dix scores prédictifs sur validation et test.
22. **Pourquoi ce dataset ?** Il est disponible dans scikit-learn, léger, numérique et adapté à une comparaison binaire rapide.
23. **Quelle est la classe positive ?** La classe maligne, recodée en 1. Le seuil de décision est 0,50.
24. **Pourquoi stratifier ?** Pour garder une proportion de classes comparable dans train, validation et test.
25. **Quelles sont les tailles des partitions ?** 341 lignes pour train, 114 pour validation et 114 pour test.
26. **Comment éviter une fuite par standardisation ?** Le scaler est ajusté dans la pipeline pendant `fit` sur les lignes de train uniquement.
27. **Pourquoi une régression logistique comme baseline ?** Elle fournit une référence binaire simple, rapide et reproductible.
28. **Pourquoi Random Forest ?** Elle permet de tester des hyperparamètres lisibles et produit une importance de variables.
29. **Qu’est-ce que `n_estimators` ?** Le nombre d’arbres de la forêt. Son augmentation accroît généralement le coût de calcul.
30. **Qu’est-ce que `max_depth` ?** La profondeur maximale d’un arbre. `None` retire cette limite explicite.
31. **Qu’est-ce que `min_samples_split` ?** Le nombre minimal d’observations requis pour envisager de scinder un nœud.
32. **Pourquoi 18 configurations ?** Trois nombres d’arbres, trois profondeurs et deux contraintes de scission.
33. **Comment choisir la meilleure configuration ?** Trier sur F1 de validation, puis ROC-AUC de validation et critères déterministes liés aux paramètres.
34. **Pourquoi réserver le test ?** Pour évaluer le modèle déjà choisi sur des observations écartées du réglage des paramètres.
35. **Comment détecter une matrice incomplète ?** Comparer le jeu attendu des identifiants à celui reçu et vérifier les doublons, le SHA et les hyperparamètres.
36. **Quelle différence entre F1 et ROC-AUC ?** F1 combine précision et rappel au seuil fixé. ROC-AUC mesure le classement des scores à travers différents seuils.
37. **Pourquoi le temps plus faible indique-t-il un gain possible ?** Pour une quantité de travail comparable, une baisse du temps réduit le coût mesuré. La charge et le matériel affectent cette observation.
38. **Qu’est-ce qu’un test logiciel vérifie ici ?** Une propriété comme la validation du schéma, le calcul d’une mesure ou la génération d’un rapport.
39. **Que signifie la couverture ?** Elle indique la part des lignes et branches du code que les tests ont exercée pendant l’exécution.
40. **Quelles sont les trois règles chiffrées ?** F1 ≥ 0,90, ROC-AUC ≥ 0,90 et baisse de F1 ≤ 0,02 sur validation.
41. **Pourquoi la dégradation peut-elle échouer avec F1 supérieur à 0,90 ?** La règle relative tolère 0,02 de baisse. La configuration peu profonde observée chute d’environ 0,0525.
42. **Pourquoi publier avant d’échouer ?** La revue doit disposer des mesures et de la raison du blocage, y compris pour un modèle rejeté.
43. **Comment rendre le gate obligatoire ?** Choisir le statut `ML Quality Gate` dans une règle de protection de `main` après une exécution.
44. **Que se passe-t-il pour une PR depuis un fork ?** Le calcul continue avec le jeton en lecture. Les preuves passent par les artefacts et le résumé du job.
45. **Pourquoi contrôler les versions numériques ?** Elles peuvent modifier les partitions, les résultats du modèle ou le calcul des scores.
46. **Que contiennent les historiques CSV et JSON ?** Les configurations, le classement, le SHA, la graine, les scores, les temps, les versions et le verdict de validation.
47. **Que prouve l’importance des variables ?** Elle décrit la réduction moyenne d’impureté associée aux variables dans cette forêt. Elle ne fournit pas une explication causale.
48. **Quelle est la principale limite empirique ?** Les scores reposent sur un petit dataset et une seule séparation. Une validation croisée imbriquée et une étude sur plusieurs graines compléteraient l’analyse.
