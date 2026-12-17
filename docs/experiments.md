# Protocole et résultats expérimentaux

Le dataset Breast Cancer Wisconsin Diagnostic est embarqué dans scikit-learn, à faible coût de calcul et sans téléchargement métier. Il comprend 357 observations bénignes et 212 observations malignes. Le projet étudie la reproductibilité d’une classification binaire dans une chaîne CI/CD.

| Partition | Taille | Fonction |
|---|---:|---|
| Train | 341 | Ajustement du modèle et du scaler |
| Validation | 114 | Classement des configurations et seuils du gate |
| Test | 114 | Évaluation finale descriptive de la configuration retenue |

La graine est 42. Classe positive `1` pour maligne, classification à probabilité ≥ 0,50. Accuracy mesure la proportion de bonnes classifications. La précision rapporte les vrais positifs aux prédictions positives. Le rappel rapporte les vrais positifs à tous les positifs réels. Le F1 est leur moyenne harmonique. La ROC-AUC utilise les probabilités et mesure la capacité de classement. Les temps sont mesurés avec une horloge monotone sur un seul lot et un fil de calcul.

La régression logistique utilise `C=1.0` et `max_iter=1000`. La référence est conservée dans `baseline/`. Le script `src.reference` régénère sur demande une référence candidate pour révision. Les versions NumPy, SciPy et scikit-learn ainsi que les empreintes doivent correspondre entre une expérimentation et la référence.

## Grille complète

| Métrique | Baseline validation | Gagnant validation | Baseline test | Gagnant test |
|---|---:|---:|---:|---:|
| Accuracy | 0,9737 | 0,9649 | 0,9649 | 0,9649 |
| Précision | 1,0000 | 0,9756 | 1,0000 | 1,0000 |
| Rappel | 0,9302 | 0,9302 | 0,9048 | 0,9048 |
| F1 | 0,9639 | 0,9524 | 0,9500 | 0,9500 |
| ROC-AUC | 1,0000 | 0,9951 | 0,9940 | 0,9954 |

La configuration retenue parmi 18 emploie 50 arbres, une profondeur maximale de 5 et `min_samples_split=5`. Le F1 validation baisse de 0,0115, dans la tolérance de 0,02. Le F1 test est inchangé. La légère différence de ROC-AUC test est un résultat observé sur 114 exemples. Le rapport conserve les temps d’entraînement et d’inférence. Comparer des temps mesurés sur des machines distinctes aide à décrire le coût mais ne suffit pas à établir un gain.

L’historique CSV et JSON conserve la trace des configurations de validation, du SHA, du seed, des versions et du verdict. Les mesures de test ne sont calculées qu’après sélection. La démonstration de régression garde une profondeur de 1 pour toute la grille rapide. [Exécutions et artefacts](demonstration.md)


[Historique vérifié de la grille complète en CSV](results/history-full.csv) · [Historique JSON avec provenance](results/history-full.json)
