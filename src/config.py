"""Read strict YAML configurations and expose typed training parameters."""

from dataclasses import dataclass
from math import isfinite
from pathlib import Path

import yaml

FOREST_DEFAULTS = {"n_estimators": 100, "max_depth": 10, "min_samples_split": 2}
LOGISTIC_DEFAULTS = {"C": 1.0, "max_iter": 1000}


def read_yaml(path: Path) -> dict:
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        raise ValueError(f"{path} must contain a YAML mapping")
    return config


def integer(value, lower=1, upper=None) -> bool:
    return type(value) is int and value >= lower and (upper is None or value <= upper)


def finite_number(value) -> bool:
    if type(value) not in (float, int):
        return False
    try:
        return isfinite(value)
    except OverflowError:
        return False


def positive_number(value) -> bool:
    return finite_number(value) and value > 0


@dataclass(frozen=True)
class Config:
    model: str
    seed: int
    params: dict

    @classmethod
    def from_mapping(cls, content: dict):
        if not isinstance(content, dict) or set(content) != {"model", "seed", "params"}:
            raise ValueError("Configuration requires model, seed and params")
        model, seed, overrides = content["model"], content["seed"], content["params"]
        if not isinstance(overrides, dict) or not integer(seed, 0, 2**32 - 1):
            raise ValueError("Invalid seed or params")
        if model == "logistic_regression":
            defaults = LOGISTIC_DEFAULTS
        elif model == "random_forest":
            defaults = FOREST_DEFAULTS
        else:
            raise ValueError(f"Unsupported model: {model}")
        if set(overrides) - defaults.keys():
            raise ValueError(f"Unknown parameters for {model}")
        params = defaults | overrides
        if model == "random_forest":
            depth = params["max_depth"]
            if not (
                integer(params["n_estimators"])
                and (depth is None or integer(depth))
                and integer(params["min_samples_split"], 2)
            ):
                raise ValueError("Invalid random forest hyperparameters")
        elif not (positive_number(params["C"]) and integer(params["max_iter"])):
            raise ValueError("Invalid logistic regression hyperparameters")
        return cls(model, seed, params)


def parse_depth(value: str):
    if value.casefold() in {"none", "null"}:
        return None
    return int(value)
