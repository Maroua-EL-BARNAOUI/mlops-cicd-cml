# P3 — CI/CD pour le Machine Learning avec CML

[![CI et CML](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/workflows/cml.yml/badge.svg?branch=main)](https://github.com/%4D%61%72%6F%75%61%2D%45%4C%2D%42%41%52%4E%41%4F%55%49/mlops-cicd-cml/actions/workflows/cml.yml)

Une proposition de modification déclenche les tests et des entraînements reproductibles. Le pipeline classe les expériences d’après leur F1 de validation, évalue la configuration retenue sur le test réservé et publie un rapport comparatif dans la pull request. Le contrôle **ML Quality Gate** applique le verdict après la publication.

## Architecture

```mermaid
flowchart LR
    A[Commit et push] --> B[GitHub Actions]
    B --> C[Tests, lint et données]
    G --> D[Tests et reprise du gagnant dans Docker]
    B --> E[Matrice Random Forest]
    E --> F[Classement validation]
    F --> G[Test final et baseline]
    G --> H[Résumé, artefacts et commentaire CML]
    C --> I[ML Quality Gate]
    D --> I
    H --> I
```

Les données Breast Cancer Wisconsin Diagnostic sont livrées par scikit-learn. Le dataset contient 569 observations, 30 variables numériques et deux classes. Il sert à une démonstration expérimentale. La classe maligne est codée 1. La baseline est une Logistic Regression avec standardisation. Random Forest est le modèle évalué dans la matrice. [Protocole et résultats](docs/experiments.md)

## Installation et exécution locale

Python 3.12 est requis. Sur Linux ou macOS, remplacez `.venv\Scripts\python.exe` par `.venv/bin/python`.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m src.data
.\.venv\Scripts\python.exe -m pytest --cov=src --cov-report=term-missing --cov-report=xml:artifacts/coverage.xml
.\.venv\Scripts\python.exe -m src.aggregate_results sweep --mode full --matrix-dir artifacts/matrix-full
.\.venv\Scripts\python.exe -m src.generate_report --mode full --matrix-dir artifacts/matrix-full --output reports/full
.\.venv\Scripts\python.exe -m src.quality_gate --enforce reports/full/gate.json
```

Une exécution isolée peut remplacer les paramètres YAML par des options CLI.

```powershell
.\.venv\Scripts\python.exe -m src.train --n-estimators 50 --max-depth None --min-samples-split 5 --output artifacts/custom
```

Le mode rapide fait varier le nombre d’arbres autour de la configuration proposée, avec profondeur et taille de scission fixes. Le mode complet évalue les 18 combinaisons de la grille 3 × 3 × 2. Choisissez des répertoires de sortie propres à chaque exécution.

## Docker

```powershell
docker build -t p3-ml .
New-Item -ItemType Directory -Force artifacts/docker
docker run --rm --mount "type=bind,source=$((Resolve-Path artifacts/docker).Path),target=/outputs" p3-ml
docker build --target test -t p3-ml:test .
docker run --rm p3-ml:test
```

L’image exécute l’entraînement sous un compte non-root et écrit le modèle, les scores, le profil d’exploration et les graphiques dans le volume. [Commandes Docker](docs/docker.md)

## GitHub Actions et CML

Le workflow principal démarre sur les pushes de `main`, sur les événements de pull request et sur demande. Le label `ml-full` ouvre le mode complet dans une PR. Les jobs de validation produisent un artefact par configuration et le job d’agrégation vérifie leur exhaustivité. CML met à jour un commentaire pour les PR du dépôt. Les courbes proviennent de fichiers PNG sur une branche de publication et pointent vers un SHA immuable. [Workflows](docs/workflow.md) · [Publication CML](docs/cml.md)

Le paquet d’artefacts final contient `report.md`, `gate.json`, `history.csv`, `history.json`, `comparison.json`, `result.json`, `exploration.json`, les figures et le modèle sérialisé. Le rapport sur GitHub Actions indique l’état des tests et du gate. La règle exige un F1 de validation ≥ 0,90, une ROC-AUC de validation ≥ 0,90 et une baisse de F1 ≤ 0,02. [Règles et protection de branche](docs/quality-gate.md)

## Résultats de la grille complète

| Modèle | F1 validation | ROC-AUC validation | F1 test | ROC-AUC test |
|---|---:|---:|---:|---:|
| Logistic Regression | 0,9639 | 1,0000 | 0,9500 | 0,9940 |
| Random Forest, 50 arbres, profondeur 5, scission 5 | 0,9524 | 0,9951 | 0,9500 | 0,9954 |

La forêt retenue passe le gate avec une baisse de F1 de validation de 0,0115. Les deux modèles donnent les mêmes valeurs pour accuracy, précision, rappel et F1 sur ce test. Les petits écarts de ROC-AUC restent descriptifs sur un lot de 114 observations.

## Organisation du dépôt

| Emplacement | Contenu |
|---|---|
| `src/` | Chargement, configuration, entraînement, évaluation, agrégation et rapports |
| `configs/` et `baseline/` | Paramètres, seuils et référence versionnée |
| `tests/` et `.github/workflows/` | Tests logiciels et intégration continue |
| `docs/` | Architecture, reproduction, démonstration, audit et rapport académique |
| `presentation/` | Présentation modifiable et guide de soutenance |

Le dépôt contient le code, les configurations et la référence compacte. Les résultats générés localement sont ignorés par Git. Sur GitHub les modèles et historiques sont disponibles dans les artefacts d’exécution.

## Démonstration et limites

- [Scénarios, pull requests et exécutions](docs/demonstration.md)
- [Audit des exigences](docs/audit.md)
- [Architecture et décisions](docs/architecture.md)
- [Tests et couverture](docs/testing.md)
- [Dépannage](docs/troubleshooting.md)

Une seule séparation stratifiée limite l’estimation de la variabilité. Une validation croisée imbriquée et la mesure de stabilité sur plusieurs graines compléteraient une étude scientifique. Le projet automatise la livraison des preuves d’expérimentation et des artefacts.

## Références officielles

- [GitHub Actions — syntaxe des workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [CML — commentaires](https://cml.dev/doc/ref/comment) et [hébergement des images](https://cml.dev/doc/image-hosting)
- [Docker — recommandations de construction](https://docs.docker.com/build/building/best-practices/)
- [scikit-learn — dataset](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_breast_cancer.html) et [prévention des fuites](https://scikit-learn.org/stable/common_pitfalls.html)
