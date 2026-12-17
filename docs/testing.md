# Tests et assurance qualité

Ruff contrôle les imports, les erreurs de portée, certaines constructions dangereuses pour la maintenance et le formatage. Actionlint a vérifié la syntaxe et les expressions des workflows.

Les tests unitaires couvrent les dimensions, les doublons, les valeurs manquantes, la stratification, les paramètres invalides, l’ajustement du scaler, les cinq scores, la direction des écarts de temps et les règles du gate. L’intégration vérifie le parcours de la baseline et de la matrice jusqu’au rapport, les huit figures et le rejet d’un lot incomplet ou attribué à un autre commit.

```bash
python -m ruff check .
python -m ruff format --check .
python -m pytest --cov=src --cov-report=term-missing \
  --cov-report=xml:artifacts/coverage.xml --junitxml=artifacts/junit.xml
```

Un test logiciel vérifie une propriété du code et de ses formats. Une évaluation ML mesure la généralisation empirique sur des observations réservées. Le contrôle final combine l’état des jobs logiciels et Docker avec le verdict expérimental. Les rapports de couverture et JUnit sont disponibles dans l’artefact de contrôles. [Exécutions de démonstration](demonstration.md)


La suite finale compte 30 tests locaux et 30 tests CI réussis. Couverture CI arrondie à 72 % en combinant lignes et branches, avec 74,41 % des lignes et 64,37 % des branches dans le [rapport XML archivé](results/coverage.xml).
