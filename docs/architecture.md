# Architecture et décisions

## Flux global et cycle d’une pull request

```mermaid
flowchart LR
    A[Modification] --> B[Commit]
    B --> C[Push]
    C --> D[Pull request]
    D --> E[GitHub Actions]
    E --> F[Tests logiciel]
    E --> G[Construction et entraînement Docker]
    E --> H[Matrice d’entraînement]
    H --> I[Évaluation finale]
    J[(Baseline main)] --> K[Comparaison]
    I --> K
    K --> L[CML et artefacts]
    F --> M{Quality Gate}
    G --> M
    L --> M
    M -->|PASS| N[Contrôle validé]
    M -->|FAIL| O[Contrôle rejeté]
```

Un commit supplémentaire à la même PR relance l’orchestration. La clé de concurrence annule les exécutions devenues obsolètes. Le commentaire CML reste associé à la PR grâce à un marqueur constant.

## Pipeline Machine Learning

```mermaid
flowchart TD
    D[Dataset embarqué] --> V[Validation des données]
    V --> S[Split stratifié, graine 42]
    S --> T[341 observations train]
    S --> A[114 observations validation]
    S --> X[114 observations test]
    T --> M[Ajustement scaler et Logistic Regression, ou Random Forest]
    M --> R[Probabilités malignes]
    R --> C[Scores de validation]
    A --> C
    C --> W[Sélection de la configuration]
    W --> Z[Évaluation finale et figures]
    X --> Z
```

Le scaler est ajusté dans le pipeline Logistic Regression sur le seul train. Random Forest utilise les variables brutes. Les empreintes des données et des indices permettent de contrôler qu’un résultat et sa référence décrivent les mêmes observations dans le même ordre.

## Orchestration de la matrice

```mermaid
flowchart LR
    P[Plan JSON] --> G1[Validation configuration 1]
    P --> G2[Validation configuration 2]
    P --> GN[Validation configuration N]
    G1 --> A[Contrôle de complétude]
    G2 --> A
    GN --> A
    A --> R[Classement F1 et départage ROC-AUC]
    R --> T[Test du gagnant]
    T --> B[Historique et rapport]
```

Le job plan construit des entrées explicites issues des trois axes. Le workflow exécute jusqu’à six jobs en parallèle. Le collecteur vérifie le SHA, l’identifiant, les versions et le protocole de chaque artefact. Le départage ensuite favorise la ROC-AUC, puis les plus petites forêts, la profondeur finie la plus faible et une taille de scission plus élevée.

## CML et Docker

```mermaid
flowchart LR
    subgraph CI[Calcul GitHub Actions]
        F[Figures PNG] --> A[Artefact du rapport]
        M[Markdown] --> A
    end
    A --> W[Job de publication PR interne]
    W --> G[(Branche cml-assets)]
    G --> U[URL brute sur SHA immuable]
    U --> R[CML met à jour le commentaire]
    W --> R
```

```mermaid
flowchart LR
    C[Code, config et dépendances] --> B[Image Python]
    B --> D[Cible tests]
    B --> R[Cible entraînement]
    R --> V[Volume des sorties]
    H[Entraînement hôte] --> Q[Comparaison des scores]
    V --> Q
```

DevOps automatise la livraison et les contrôles logiciels par collaboration entre développement et exploitation. MLOps y ajoute la gestion des données, des modèles, des métriques et de leur reproductibilité. Ici, la CI valide chaque proposition. La livraison continue conserve les preuves d’exécution et des modèles expérimentaux prêts à être inspectés.
