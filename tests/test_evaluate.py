import numpy as np
import pytest

from src.evaluate import calculate_metrics


def test_binary_metrics():
    y = np.array([0, 0, 1, 1])
    scores = np.array([0.2, 0.1, 0.4, 0.5])
    actual = calculate_metrics(y, scores)
    assert actual == pytest.approx(
        {"accuracy": 0.75, "precision": 1, "recall": 0.5, "f1": 2 / 3, "roc_auc": 1}
    )


def test_no_positive_prediction_uses_zero_precision():
    actual = calculate_metrics(np.array([0, 1]), np.array([0.1, 0.2]))
    assert actual["f1"] == actual["precision"] == 0
