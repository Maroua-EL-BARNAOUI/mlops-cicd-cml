import json

import pytest

from src.aggregate_results import aggregate, grid, matrix_payload
from src.config import Config
from src.data import read_json, write_json
from src.generate_report import PLOTS, finalize
from src.train import commit_sha, experiment_id, run


def run_matrix(tmp_path):
    cfg = Config.from_mapping({"model": "random_forest", "seed": 42, "params": {"max_depth": 5}})
    base = Config.from_mapping({"model": "logistic_regression", "seed": 42, "params": {}})
    baseline = run(base, tmp_path / "base-run", final=True)
    ref = tmp_path / "baseline"
    metrics = baseline.pop("metrics")
    write_json(ref / "metrics.json", metrics)
    write_json(ref / "metadata.json", baseline)
    for item in grid(cfg, "quick"):
        run(item, tmp_path / "matrix" / experiment_id(item))
    return cfg, ref, baseline | {"metrics": metrics}


def test_full_pipeline(tmp_path):
    config, reference, _ = run_matrix(tmp_path)
    assert len(matrix_payload(config, "full")["include"]) == 18
    rules = tmp_path / "gate.yaml"
    rules.write_text("min_f1: 0.90\nmin_roc_auc: 0.90\nmax_f1_drop: 0.02\n")
    out = tmp_path / "report"
    verdict = finalize(
        config, "quick", tmp_path / "matrix", out, reference, rules, "demo", "success"
    )
    assert verdict == read_json(out / "gate.json")
    assert "test" in read_json(out / "result.json")["metrics"]
    history = read_json(out / "history.json")["experiments"]
    assert len(history) == 3
    assert all(list(item["metrics"]) == ["validation"] for item in history)
    assert [item["metrics"]["validation"]["f1"] for item in history] == sorted(
        [item["metrics"]["validation"]["f1"] for item in history], reverse=True
    )
    report = (out / "report.md").read_text(encoding="utf-8")
    assert "Commit" in report and "ROC-AUC" in report and "success" in report
    for name in PLOTS:
        assert (out / "figures" / f"{name}.png").stat().st_size > 5000
        assert f"(figures/{name}.png)" in report


def test_aggregation_rejects_incomplete_and_misattributed_results(tmp_path):
    config, _, baseline = run_matrix(tmp_path)
    matrix = tmp_path / "matrix"
    first = next(matrix.glob("*/result.json"))
    record = json.loads(first.read_text(encoding="utf-8"))
    first.unlink()
    rules = {"min_f1": 0.9, "min_roc_auc": 0.9, "max_f1_drop": 0.02}
    with pytest.raises(ValueError, match="Missing experiments"):
        aggregate(matrix, config, "quick", baseline, rules, commit_sha())
    write_json(first, record | {"commit_sha": "different"})
    with pytest.raises(ValueError, match="Invalid configuration, commit"):
        aggregate(matrix, config, "quick", baseline, rules, commit_sha())
