from copy import deepcopy

import pytest

from src.evaluate import SCORES, TIMES
from src.quality_gate import evaluate_gate, load_thresholds
from src.train import COMPARABLE_LIBRARIES

RULE = {"min_f1": 0.90, "min_roc_auc": 0.90, "max_f1_drop": 0.02}


@pytest.fixture
def baseline():
    metrics = dict.fromkeys(SCORES, 0.95) | dict.fromkeys(TIMES, 0.01)
    return {
        "protocol": {"seed": 42},
        "versions": dict.fromkeys(COMPARABLE_LIBRARIES, "1"),
        "metrics": {"validation": metrics.copy(), "test": metrics.copy()},
    }


def test_exact_boundary_passes(baseline):
    candidate = deepcopy(baseline)
    candidate["metrics"]["validation"]["f1"] = 0.93
    assert evaluate_gate(candidate, baseline, RULE)["status"] == "PASS"


def test_regression_detected_with_scores_above_absolute_floors(baseline):
    candidate = deepcopy(baseline)
    candidate["metrics"]["validation"]["f1"] = 0.92
    verdict = evaluate_gate(candidate, baseline, RULE)
    assert verdict["status"] == "FAIL"
    assert "Delta F1" in verdict["issues"][0]


@pytest.mark.parametrize("failure", ["missing-test", "protocol", "version", "nan"])
def test_gate_fails_closed(baseline, failure):
    candidate = deepcopy(baseline)
    if failure == "protocol":
        candidate["protocol"]["seed"] = 43
    elif failure == "version":
        candidate["versions"]["numpy"] = "2"
    elif failure == "missing-test":
        del candidate["metrics"]["test"]
    else:
        candidate["metrics"]["validation"]["roc_auc"] = float("nan")
    assert evaluate_gate(candidate, baseline, RULE)["status"] == "FAIL"


def test_malformed_thresholds_rejected(tmp_path):
    path = tmp_path / "gate.yaml"
    path.write_text("min_f1: yes\nmin_roc_auc: 0.90\nmax_f1_drop: 0.02\n")
    with pytest.raises(ValueError):
        load_thresholds(path)
