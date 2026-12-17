"""Explicitly regenerate a baseline after reviewing the shared protocol."""

import argparse
from pathlib import Path

from src.config import Config, read_yaml
from src.data import write_json
from src.train import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/baseline.yaml"))
    parser.add_argument("--workdir", type=Path, default=Path("artifacts/reference"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    config = Config.from_mapping(read_yaml(args.config))
    if config.model != "logistic_regression":
        parser.error("Baseline must use logistic_regression")
    record = run(config, args.workdir, final=True)
    metrics = record.pop("metrics")
    write_json(args.output / "metrics.json", metrics)
    write_json(args.output / "metadata.json", record)
    print(f"Baseline written to {args.output}")


if __name__ == "__main__":
    main()
