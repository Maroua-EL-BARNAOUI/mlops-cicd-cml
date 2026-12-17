from dataclasses import replace

import numpy as np
import pytest

from src.data import explore, load_data, protocol, split_indices, validate_data


def test_stratified_reproducible_partitions():
    dataset = load_data()
    splits = split_indices(dataset.labels, 42)
    assert dataset.features.shape == (569, 30)
    assert [len(rows) for rows in splits.values()] == [341, 114, 114]
    assert np.array_equal(np.sort(np.concatenate(list(splits.values()))), np.arange(569))
    for name, rows in splits.items():
        np.testing.assert_array_equal(rows, split_indices(dataset.labels, 42)[name])
        assert abs(dataset.labels[rows].mean() - dataset.labels.mean()) < 0.01
    assert protocol(dataset, splits, 42) != protocol(dataset, split_indices(dataset.labels, 43), 43)
    assert len(explore(dataset, splits["train"])["training_features"]) == 30


@pytest.mark.parametrize("invalidity", ["missing", "duplicates", "dimensions"])
def test_validation_rejects_invalid_inputs(invalidity):
    dataset = load_data()
    values = dataset.features.copy()
    if invalidity == "missing":
        values[0, 0] = np.nan
    elif invalidity == "duplicates":
        values[0] = values[1]
    else:
        values = values[:, :-1]
    with pytest.raises(ValueError):
        validate_data(replace(dataset, features=values))
