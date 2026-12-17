import joblib
import numpy as np
import pytest

from src.config import Config, parse_depth
from src.data import load_data, split_indices
from src.train import run


def settings(model="random_forest", **params):
    return {"model": model, "seed": 42, "params": params}


@pytest.mark.parametrize(
    "params",
    [
        {"n_estimators": 0},
        {"n_estimators": True},
        {"max_depth": -2},
        {"min_samples_split": 1},
        {"unknown": 5},
    ],
)
def test_invalid_parameters(params):
    with pytest.raises(ValueError):
        Config.from_mapping(settings(**params))


def test_depth_and_config():
    assert parse_depth("None") is None
    assert parse_depth("5") == 5
    with pytest.raises(ValueError):
        Config.from_mapping(settings("logistic_regression", C=float("nan")))


def test_training_and_reproducibility(tmp_path):
    config = Config.from_mapping(settings(n_estimators=5, max_depth=None))
    results = [run(config, tmp_path / str(index), save_model=True) for index in range(2)]
    assert all(set(result["metrics"]) == {"validation"} for result in results)
    assert results[0]["protocol"] == results[1]["protocol"]
    assert results[0]["experiment_id"] == "rf-n5-dnone-s2"
    models = [joblib.load(tmp_path / str(index) / "model.joblib") for index in range(2)]
    data = load_data()
    np.testing.assert_array_equal(
        models[0].predict_proba(data.features), models[1].predict_proba(data.features)
    )


def test_scaler_trains_on_train_set(tmp_path):
    config = Config.from_mapping(settings("logistic_regression"))
    run(config, tmp_path, save_model=True)
    scaler = joblib.load(tmp_path / "model.joblib")["standardscaler"]
    data = load_data()
    index = split_indices(data.labels, 42)["train"]
    np.testing.assert_allclose(scaler.mean_, data.features[index].mean(axis=0))
