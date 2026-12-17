"""Compare deterministic scores and data partitions across two environments."""

import argparse
import math
from pathlib import Path

from src.compare import compatible
from src.data import read_json, write_json
from src.evaluate import SCORES


def compare_runs(reference: dict, candidate: dict) -> dict:
    for key in ("config", "commit_sha", "experiment_id"):
        if reference[key] != candidate[key]:
            raise ValueError(f"Different {key} between runs")
    if not compatible(reference, candidate):
        raise ValueError("Different data partitions or library versions")
    if set(reference["metrics"]) != {"validation", "test"} or set(candidate["metrics"]) != {
        "validation",
        "test",
    }:
        raise ValueError("Both runs must include validation and test")
    partitions = {}
    for part, original in reference["metrics"].items():
        other = candidate["metrics"][part]
        for key in SCORES:
            if not math.isclose(original[key], other[key], rel_tol=0, abs_tol=1e-12):
                raise ValueError(f"Score differs: {part}.{key} ({original[key]}, {other[key]})")
        partitions[part] = {key: original[key] for key in SCORES}
    return {
        "status": "PASS",
        "absolute_tolerance": 1e-12,
        "matching_scores": partitions,
        "commit_sha": reference["commit_sha"],
        "experiment_id": reference["experiment_id"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = compare_runs(read_json(args.reference), read_json(args.candidate))
    write_json(args.output, result)
    print(f"{result['status']} · 10 predictive scores match")


if __name__ == "__main__":
    main()
