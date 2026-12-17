import pytest

from src.compare import comparison, valid_metrics
from src.evaluate import SCORES, TIMES


def test_metrics_and_time_directions():
    reference = dict.fromkeys(SCORES, 0.90) | dict.fromkeys(TIMES, 0.10)
    candidate = reference | {"f1": 0.92, "train_seconds": 0.01, "inference_seconds": 0.25}
    results = {row["key"]: row for row in comparison(reference, candidate)}
    assert results["f1"]["delta"] == pytest.approx(0.02)
    assert results["f1"]["status"] == "Amélioration"
    assert results["roc_auc"]["status"] == "Stable"
    assert results["train_seconds"]["status"] == "Plus rapide"
    assert results["inference_seconds"]["status"] == "Plus lent"


@pytest.mark.parametrize("value", [-0.1, 1.1, float("nan"), float("inf"), True, "0.90"])
def test_invalid_metrics(value):
    good = dict.fromkeys(SCORES, 0.90) | dict.fromkeys(TIMES, 0.10)
    bad = good | {"f1": value}
    assert not valid_metrics(bad)
    with pytest.raises(ValueError):
        comparison(good, bad)
