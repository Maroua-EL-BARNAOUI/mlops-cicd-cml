"""Compute binary metrics and export model evaluation figures."""

from pathlib import Path
from time import perf_counter

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)

from src.data import CLASS_NAMES, POSITIVE_LABEL

SCORES = {
    "accuracy": "Accuracy",
    "precision": "Précision",
    "recall": "Rappel",
    "f1": "F1-score",
    "roc_auc": "ROC-AUC",
}
TIMES = {"train_seconds": "Entraînement (s)", "inference_seconds": "Inférence (s)"}
METRICS = SCORES | TIMES
BLUE = "#136487"
GREEN = "#1C826E"
INK = "#173249"
LIGHT = "#DCE8EF"


def style_axes(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=LIGHT, linewidth=0.8)


def save_figure(fig, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, facecolor="white", bbox_inches="tight", pad_inches=0.22)
    plt.close(fig)


def predict_positive(model, features) -> tuple[np.ndarray, float]:
    positive_index = int(np.flatnonzero(model.classes_ == POSITIVE_LABEL)[0])
    start = perf_counter()
    probabilities = model.predict_proba(features)[:, positive_index]
    return probabilities, perf_counter() - start


def calculate_metrics(labels, probabilities) -> dict:
    predictions = (probabilities >= 0.5).astype(int)
    return {
        "accuracy": float(accuracy_score(labels, predictions)),
        "precision": float(precision_score(labels, predictions, zero_division=0)),
        "recall": float(recall_score(labels, predictions, zero_division=0)),
        "f1": float(f1_score(labels, predictions, zero_division=0)),
        "roc_auc": float(roc_auc_score(labels, probabilities)),
    }


def make_figures(labels, probabilities, model, feature_names, directory: Path):
    predictions = (probabilities >= 0.5).astype(int)
    matrix = confusion_matrix(labels, predictions, labels=[0, 1])
    fig, ax = plt.subplots(figsize=(4.6, 3.6), layout="constrained")
    ax.imshow(matrix, cmap="Blues")
    for (row, column), count in np.ndenumerate(matrix):
        ax.text(
            column,
            row,
            str(count),
            ha="center",
            va="center",
            fontsize=15,
            color="white" if count > matrix.max() / 2 else INK,
        )
    ax.set(
        xticks=[0, 1],
        yticks=[0, 1],
        xticklabels=CLASS_NAMES,
        yticklabels=CLASS_NAMES,
        xlabel="Classe prédite",
        ylabel="Classe réelle",
        title="Matrice de confusion · test",
    )
    save_figure(fig, directory / "confusion.png")

    fpr, tpr, _ = roc_curve(labels, probabilities)
    precision, recall, _ = precision_recall_curve(labels, probabilities)
    curves = [
        (
            "roc",
            fpr,
            tpr,
            "Taux de faux positifs",
            "Taux de vrais positifs",
            f"AUC = {roc_auc_score(labels, probabilities):.3f}",
        ),
        (
            "precision-recall",
            recall,
            precision,
            "Rappel",
            "Précision",
            f"AP = {average_precision_score(labels, probabilities):.3f}",
        ),
    ]
    for name, x, y, xlabel, ylabel, legend in curves:
        fig, ax = plt.subplots(figsize=(5.1, 3.5), layout="constrained")
        ax.plot(x, y, color=BLUE, linewidth=2.2, label=legend)
        if name == "roc":
            ax.plot([0, 1], [0, 1], linestyle="--", color="#71869A", label="Aléatoire")
        else:
            ax.axhline(labels.mean(), linestyle="--", color="#71869A", label="Prévalence")
        ax.set(
            xlim=(0, 1.01),
            ylim=(0, 1.04),
            xlabel=xlabel,
            ylabel=ylabel,
            title=f"Courbe {name.upper()} · test",
        )
        style_axes(ax)
        ax.legend(loc="lower right")
        save_figure(fig, directory / f"{name}.png")

    if hasattr(model, "feature_importances_"):
        ranking = np.argsort(model.feature_importances_)[-10:]
        fig, ax = plt.subplots(figsize=(6.8, 4), layout="constrained")
        ax.barh(
            [feature_names[index] for index in ranking],
            model.feature_importances_[ranking],
            color=BLUE,
        )
        ax.set(
            xlabel="Diminution moyenne de l'impureté",
            title="Variables les plus importantes · Random Forest",
        )
        ax.spines[["top", "right"]].set_visible(False)
        save_figure(fig, directory / "importance.png")
