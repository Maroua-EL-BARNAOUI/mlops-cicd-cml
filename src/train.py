"""Fit one experiment and persist its metrics, protocol and experimental trace."""

import argparse
import os
import subprocess
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from platform import python_version
from time import perf_counter

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from src.config import Config, parse_depth, read_yaml
from src.data import explore, load_data, protocol, split_indices, write_json
from src.evaluate import calculate_metrics, make_figures, predict_positive

LIBRARIES = ("numpy", "scipy", "scikit-learn", "joblib", "matplotlib", "PyYAML", "threadpoolctl")
COMPARABLE_LIBRARIES = ("numpy", "scipy", "scikit-learn")


def commit_sha() -> str:
    if sha := os.getenv("EXPERIMENT_SHA"):
        return sha
    for variable in ("GITHUB_SHA", "SOURCE_SHA"):
        if sha := os.getenv(variable):
            return sha
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def experiment_id(config: Config) -> str:
    if config.model == "logistic_regression":
        return "logistic-regression"
    params = config.params
    depth = "none" if params["max_depth"] is None else params["max_depth"]
    return f"rf-n{params['n_estimators']}-d{depth}-s{params['min_samples_split']}"


def build_model(config: Config):
    if config.model == "logistic_regression":
        return make_pipeline(
            StandardScaler(), LogisticRegression(random_state=config.seed, **config.params)
        )
    return RandomForestClassifier(random_state=config.seed, n_jobs=1, **config.params)


def run(config: Config, output: Path, *, final: bool = False, save_model: bool = False) -> dict:
    started = perf_counter()
    dataset = load_data()
    splits = split_indices(dataset.labels, config.seed)
    model = build_model(config)
    train = splits["train"]

    with threadpool_limits(limits=1):
        fit_start = perf_counter()
        model.fit(dataset.features[train], dataset.labels[train])
        train_seconds = perf_counter() - fit_start

        metrics = {}
        for partition in ("validation", "test") if final else ("validation",):
            rows = splits[partition]
            y = dataset.labels[rows]
            probabilities, inference_seconds = predict_positive(model, dataset.features[rows])
            metrics[partition] = calculate_metrics(y, probabilities) | {
                "train_seconds": train_seconds,
                "inference_seconds": inference_seconds,
            }

    if final:
        make_figures(y, probabilities, model, dataset.feature_names, output / "figures")
        write_json(output / "exploration.json", explore(dataset, train))

    if save_model or final:
        output.mkdir(parents=True, exist_ok=True)
        joblib.dump(model, output / "model.joblib", compress=3)

    record = {
        "experiment_id": experiment_id(config),
        "commit_sha": commit_sha(),
        "config": asdict(config),
        "protocol": protocol(dataset, splits, config.seed),
        "versions": {"python": python_version()} | {name: version(name) for name in LIBRARIES},
        "metrics": metrics,
        "elapsed_seconds": perf_counter() - started,
        "quality_gate": "NOT_EVALUATED",
    }
    write_json(output / "result.json", record)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/experiment.yaml"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/experiment"))
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--save-model", action="store_true")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--n-estimators", type=int)
    parser.add_argument("--max-depth", type=parse_depth, default=argparse.SUPPRESS)
    parser.add_argument("--min-samples-split", type=int)
    args = parser.parse_args()

    mapping = read_yaml(args.config)
    if args.seed is not None:
        mapping["seed"] = args.seed
    for parameter in ("n_estimators", "max_depth", "min_samples_split"):
        if hasattr(args, parameter) and (
            parameter == "max_depth" or getattr(args, parameter) is not None
        ):
            mapping["params"][parameter] = getattr(args, parameter)
    result = run(
        Config.from_mapping(mapping), args.output, final=args.final, save_model=args.save_model
    )
    print(
        f"{result['experiment_id']} · F1 validation = {result['metrics']['validation']['f1']:.4f}"
    )


if __name__ == "__main__":
    main()
