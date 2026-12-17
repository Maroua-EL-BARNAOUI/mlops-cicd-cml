"""Define the two grids, validate incoming results and rank by validation only."""

import argparse
import csv
import itertools
import json
import os
from dataclasses import asdict, replace
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from src.compare import compatible, valid_metrics
from src.config import Config, read_yaml
from src.data import read_json, write_json
from src.evaluate import BLUE, GREEN, METRICS, save_figure, style_axes
from src.quality_gate import evaluate_gate
from src.train import experiment_id, run


def grid(config: Config, mode: str) -> list[Config]:
    if config.model != "random_forest":
        raise ValueError("Matrix requires random_forest")
    if mode == "full":
        axes = (50, 100, 200), (5, 10, None), (2, 5)
    elif mode == "quick":
        values = sorted({50, 100, 200, config.params["n_estimators"]})
        axes = values, (config.params["max_depth"],), (config.params["min_samples_split"],)
    else:
        raise ValueError(f"Unknown matrix mode: {mode}")
    return [
        replace(
            config,
            params=dict(
                zip(("n_estimators", "max_depth", "min_samples_split"), values, strict=True)
            ),
        )
        for values in itertools.product(*axes)
    ]


def matrix_payload(config: Config, mode: str) -> dict:
    return {
        "include": [
            {"id": experiment_id(item), "config": json.dumps(asdict(item), separators=(",", ":"))}
            for item in grid(config, mode)
        ]
    }


def aggregate(
    source: Path, config: Config, mode: str, baseline: dict, thresholds: dict, expected_commit: str
) -> list[dict]:
    expected = {experiment_id(item): asdict(item) for item in grid(config, mode)}
    records = {}
    for path in sorted(source.glob("*/result.json")):
        record = read_json(path)
        item = record.get("experiment_id")
        if item not in expected or item in records:
            raise ValueError(f"Unexpected or duplicate experiment: {item}")
        metrics = record.get("metrics", {})
        if (
            record.get("config") != expected[item]
            or record.get("commit_sha") != expected_commit
            or set(metrics) != {"validation"}
            or not valid_metrics(metrics.get("validation"))
            or not compatible(baseline, record)
        ):
            raise ValueError(f"Invalid configuration, commit, metrics or protocol for {item}")
        record["quality_gate"] = evaluate_gate(record, baseline, thresholds, final=False)["status"]
        records[item] = record
    if missing := expected.keys() - records.keys():
        raise ValueError(f"Missing experiments: {', '.join(sorted(missing))}")
    return sorted(
        records.values(),
        key=lambda record: (
            -record["metrics"]["validation"]["f1"],
            -record["metrics"]["validation"]["roc_auc"],
            record["config"]["params"]["n_estimators"],
            record["config"]["params"]["max_depth"] or float("inf"),
            -record["config"]["params"]["min_samples_split"],
            record["experiment_id"],
        ),
    )


def write_history(records: list[dict], destination: Path, mode: str) -> None:
    write_json(destination / "history.json", {"mode": mode, "experiments": records})
    with (destination / "history.csv").open("w", newline="", encoding="utf-8") as stream:
        names = (
            "rank",
            "experiment_id",
            "commit_sha",
            "seed",
            "n_estimators",
            "max_depth",
            "min_samples_split",
            *METRICS,
            "elapsed_seconds",
            "quality_gate",
            "versions",
        )
        writer = csv.DictWriter(stream, names)
        writer.writeheader()
        for rank, item in enumerate(records, 1):
            writer.writerow(
                {
                    "rank": rank,
                    "experiment_id": item["experiment_id"],
                    "commit_sha": item["commit_sha"],
                    "seed": item["config"]["seed"],
                    **item["config"]["params"],
                    **item["metrics"]["validation"],
                    "elapsed_seconds": item["elapsed_seconds"],
                    "quality_gate": item["quality_gate"],
                    "versions": json.dumps(item["versions"], sort_keys=True),
                }
            )


def matrix_figures(records: list[dict], destination: Path):
    points = [(row["metrics"]["validation"], row["config"]["params"]) for row in records]
    trees = sorted({params["n_estimators"] for _, params in points})
    depths = sorted({params["max_depth"] for _, params in points}, key=lambda d: d or float("inf"))
    splits = sorted({params["min_samples_split"] for _, params in points})
    fig, axes = plt.subplots(
        1, len(splits), squeeze=False, figsize=(4.4 * len(splits), 3.4), layout="constrained"
    )
    minimum = max(0.0, min(metrics["f1"] for metrics, _ in points) - 0.015)
    for ax, split in zip(axes[0], splits, strict=True):
        values = np.full((len(depths), len(trees)), np.nan)
        for metrics, params in points:
            if params["min_samples_split"] == split:
                values[depths.index(params["max_depth"]), trees.index(params["n_estimators"])] = (
                    metrics["f1"]
                )
        high = max(0.901, minimum + 0.09, float(np.nanmax(values)))
        image = ax.imshow(values, vmin=minimum, vmax=min(1, high), cmap="YlGnBu", aspect="auto")
        for (row, column), value in np.ndenumerate(values):
            if np.isfinite(value):
                ax.text(
                    column,
                    row,
                    f"{value:.3f}",
                    ha="center",
                    va="center",
                    color="white" if image.norm(value) > 0.62 else "#173249",
                )
        ax.set(
            xticks=range(len(trees)),
            xticklabels=trees,
            yticks=range(len(depths)),
            yticklabels=[value if value is not None else "Illimitée" for value in depths],
            xlabel="Nombre d'arbres",
            ylabel="Profondeur maximale",
            title=f"min_samples_split = {split}",
        )
    fig.colorbar(image, ax=axes.ravel().tolist(), label="F1")
    fig.suptitle("F1 sur la validation · grille Random Forest")
    save_figure(fig, destination / "heatmap.png")

    fig, ax = plt.subplots(figsize=(6.5, 3.8), layout="constrained")
    for count in trees:
        subset = [metrics for metrics, params in points if params["n_estimators"] == count]
        ax.scatter(
            [1e3 * item["train_seconds"] for item in subset],
            [item["f1"] for item in subset],
            label=f"{count} arbres",
            alpha=0.8,
        )
    score = points[0][0]
    ax.scatter(
        [1e3 * score["train_seconds"]],
        [score["f1"]],
        s=160,
        marker="*",
        edgecolors="white",
        linewidths=0.6,
        color=GREEN,
        label="Sélection",
    )
    low, high = min(m["f1"] for m, _ in points), max(m["f1"] for m, _ in points)
    ax.set(
        xlabel="Entraînement (ms)",
        ylabel="F1 validation",
        ylim=(max(0, low - 0.035), min(1.01, high + 0.025)),
        title="F1 en fonction du coût d'entraînement",
    )
    style_axes(ax)
    ax.legend(loc="best", fontsize=8, labelcolor=BLUE)
    save_figure(fig, destination / "cost.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["plan", "sweep"])
    parser.add_argument("--config", type=Path, default=Path("configs/experiment.yaml"))
    parser.add_argument("--mode", choices=["quick", "full"], default="quick")
    parser.add_argument("--matrix-dir", type=Path, default=Path("artifacts/matrix"))
    args = parser.parse_args()
    config = Config.from_mapping(read_yaml(args.config))
    if args.operation == "plan":
        payload = json.dumps(matrix_payload(config, args.mode), separators=(",", ":"))
        print(payload)
        if output_file := os.getenv("GITHUB_OUTPUT"):
            with Path(output_file).open("a", encoding="utf-8") as stream:
                stream.write(f"matrix={payload}\n")
    else:
        for item in grid(config, args.mode):
            run(item, args.matrix_dir / experiment_id(item))
        print(f"{len(grid(config, args.mode))} validation results in {args.matrix_dir}")


if __name__ == "__main__":
    main()
