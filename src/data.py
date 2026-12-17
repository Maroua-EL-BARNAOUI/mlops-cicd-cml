"""Validate the embedded dataset and define the shared split protocol."""

import argparse
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split

DATASET = "Breast Cancer Wisconsin Diagnostic"
SPLITS = ("train", "validation", "test")
POSITIVE_LABEL = 1
CLASS_NAMES = ("Bénigne", "Maligne")


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Dataset:
    features: np.ndarray
    labels: np.ndarray
    feature_names: tuple[str, ...]


def validate_data(dataset: Dataset) -> None:
    features, labels = dataset.features, dataset.labels
    if features.shape != (569, 30) or labels.shape != (569,):
        raise ValueError("Unexpected dataset dimensions")
    if len(set(dataset.feature_names)) != features.shape[1]:
        raise ValueError("Missing or duplicate feature names")
    if not np.isfinite(features).all():
        raise ValueError("Dataset contains missing or non-finite features")
    if set(labels) != {0, 1} or np.bincount(labels).tolist() != [357, 212]:
        raise ValueError("Unexpected binary target distribution")
    if np.unique(features, axis=0).shape[0] != len(labels):
        raise ValueError("Duplicate feature rows could cross split boundaries")


def load_data() -> Dataset:
    cancer = load_breast_cancer()
    dataset = Dataset(cancer.data, 1 - cancer.target, tuple(cancer.feature_names))
    validate_data(dataset)
    return dataset


def split_indices(labels: np.ndarray, seed: int) -> dict[str, np.ndarray]:
    indices = np.arange(len(labels))
    train, holdout = train_test_split(indices, test_size=0.4, stratify=labels, random_state=seed)
    validation, test = train_test_split(
        holdout, test_size=0.5, stratify=labels[holdout], random_state=seed
    )
    return dict(zip(SPLITS, (train, validation, test), strict=True))


def protocol(dataset: Dataset, splits: dict[str, np.ndarray], seed: int) -> dict:
    feature_bytes = dataset.features.astype("<f8").tobytes()
    target_bytes = dataset.labels.astype("<i8").tobytes()
    return {
        "version": 1,
        "dataset": DATASET,
        "data_sha256": hashlib.sha256(feature_bytes + target_bytes).hexdigest(),
        "features": dataset.features.shape[1],
        "samples": len(dataset.labels),
        "seed": seed,
        "positive_label": POSITIVE_LABEL,
        "classification_threshold": 0.5,
        "strategy": "stratified 60/20/20; fit train only",
        "partitions": {
            key: {
                "size": len(index),
                "positive": int(dataset.labels[index].sum()),
                "sha256": hashlib.sha256(index.astype("<i8").tobytes()).hexdigest(),
            }
            for key, index in splits.items()
        },
    }


def explore(dataset: Dataset, train: np.ndarray) -> dict:
    """Describe training features without profiling the held-out partitions."""
    values = dataset.features[train]
    return {
        "training_features": {
            name: {
                "min": float(values[:, index].min()),
                "median": float(np.median(values[:, index])),
                "max": float(values[:, index].max()),
                "mean": float(values[:, index].mean()),
                "std": float(values[:, index].std()),
            }
            for index, name in enumerate(dataset.feature_names)
        },
        "missing_values": int(np.isnan(values).sum()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("artifacts/data.json"))
    args = parser.parse_args()
    dataset = load_data()
    splits = split_indices(dataset.labels, args.seed)
    write_json(
        args.output,
        {"protocol": protocol(dataset, splits, args.seed), **explore(dataset, splits["train"])},
    )
    print(f"Validated {len(dataset.labels)} observations and wrote {args.output}")


if __name__ == "__main__":
    main()
