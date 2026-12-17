# Docker

L’image Python 3.12.11 slim Bookworm installe les dépendances épinglées. La cible par défaut lance le modèle configuré sous l’utilisateur Linux `ml` de UID 10001. Les modèles et les images écrits dans le volume restent accessibles hors de l’image. La cible `test` inclut pytest et les tests.

## Construction et entraînement

```bash
docker build --build-arg "SOURCE_SHA=$(git rev-parse HEAD)" -t p3-ml .
mkdir -p artifacts/docker
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp \
  -v "$PWD/artifacts/docker:/outputs" p3-ml
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp \
  -v "$PWD/artifacts/docker:/outputs" p3-ml \
  python -m src.train --n-estimators 50 --max-depth none --min-samples-split 5 \
  --final --output /outputs/custom
```

Sous PowerShell, le README indique la syntaxe du montage Docker Desktop. Le répertoire de sortie doit être accessible en écriture au conteneur. Sur Linux natif, le passage de l’UID hôte évite de changer les droits du répertoire de sortie.

## Tests et comparaison

```bash
docker build --target test -t p3-ml:test .
docker run --rm p3-ml:test
python -m src.train --final --output artifacts/host
python -m src.compare_runtime artifacts/host/result.json artifacts/docker/result.json \
  --output artifacts/docker/reproducibility.json
```

Après agrégation, le workflow reprend la configuration choisie sur la validation dans le rapport. Il compare les deux partitions, la graine, les hyperparamètres et les versions numériques. Les cinq scores par partition concordent à une tolérance absolue de 10⁻¹². Les temps sont conservés à titre descriptif. [Docker et les volumes](https://docs.docker.com/engine/storage/bind-mounts/)


[Comparaison des dix scores hôte/conteneur produite par GitHub Actions](results/reproducibility-docker.json)
