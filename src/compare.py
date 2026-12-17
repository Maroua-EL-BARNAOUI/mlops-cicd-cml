"""Compare measurements from equivalent evaluation protocols."""

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from src.config import finite_number
from src.data import read_json
from src.evaluate import BLUE, GREEN, METRICS, SCORES, TIMES, save_figure, style_axes
from src.train import COMPARABLE_LIBRARIES


def load_baseline(directory: Path) -> dict:
    metadata = read_json(directory / "metadata.json")
    return metadata | {"metrics": read_json(directory / "metrics.json")}


def valid_metrics(metrics) -> bool:
    if not isinstance(metrics, dict) or not METRICS.keys() <= metrics.keys():
        return False
    return all(
        finite_number(metrics[key]) and metrics[key] >= 0 and (key in TIMES or metrics[key] <= 1)
        for key in METRICS
    )


def compatible(baseline: dict, candidate: dict) -> bool:
    baseline_protocol = baseline.get("protocol")
    versions = baseline.get("versions", {})
    current = candidate.get("versions", {})
    return (
        bool(baseline_protocol)
        and baseline_protocol == candidate.get("protocol")
        and all(
            versions.get(name) and versions[name] == current.get(name)
            for name in COMPARABLE_LIBRARIES
        )
    )


def comparison(baseline: dict, candidate: dict) -> list[dict]:
    if not (valid_metrics(baseline) and valid_metrics(candidate)):
        raise ValueError("Invalid metrics for comparison")
    rows = []
    for key, label in METRICS.items():
        delta = candidate[key] - baseline[key]
        gain = -delta if key in TIMES else delta
        status = (
            "Stable"
            if math.isclose(delta, 0, abs_tol=1e-12)
            else ("Amélioration" if gain > 0 else "Régression")
        )
        if key in TIMES and status != "Stable":
            status = "Plus rapide" if gain > 0 else "Plus lent"
        rows.append(
            {
                "key": key,
                "label": label,
                "baseline": baseline[key],
                "candidate": candidate[key],
                "delta": delta,
                "status": status,
            }
        )
    return rows


def comparison_figures(baseline: dict, candidate: dict, output: Path):
    fig, ax = plt.subplots(figsize=(7, 3.6), layout="constrained")
    positions = np.arange(len(SCORES))
    ax.bar(
        positions - 0.18,
        [baseline[key] for key in SCORES],
        width=0.36,
        color=BLUE,
        label="Baseline",
    )
    ax.bar(
        positions + 0.18,
        [candidate[key] for key in SCORES],
        width=0.36,
        color=GREEN,
        label="Random Forest",
    )
    ax.set(
        xticks=positions,
        xticklabels=SCORES.values(),
        ylim=(0, 1.09),
        title="Comparaison des scores sur le test",
        ylabel="Score",
    )
    style_axes(ax)
    ax.legend(loc="lower center", ncols=2)
    save_figure(fig, output / "scores.png")

    fig, ax = plt.subplots(figsize=(6.5, 3.5), layout="constrained")
    positions = np.arange(2)
    ax.bar(
        positions - 0.18,
        [1000 * baseline[key] for key in TIMES],
        width=0.36,
        color=BLUE,
        label="Baseline",
    )
    ax.bar(
        positions + 0.18,
        [1000 * candidate[key] for key in TIMES],
        width=0.36,
        color=GREEN,
        label="Random Forest",
    )
    ax.set(
        xticks=positions,
        xticklabels=("Entraînement", "Inférence du lot"),
        ylabel="Millisecondes",
        title="Temps mesurés · environnements possibles différents",
    )
    style_axes(ax)
    ax.legend()
    save_figure(fig, output / "times.png")
