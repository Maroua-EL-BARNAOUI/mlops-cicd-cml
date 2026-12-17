"""Evaluate reproducibility and predictive quality; optionally enforce the verdict."""

import argparse
import sys
from pathlib import Path

from src.compare import compatible, valid_metrics
from src.config import finite_number, read_yaml
from src.data import read_json

THRESHOLDS = {"min_f1", "min_roc_auc", "max_f1_drop"}


def load_thresholds(path: Path) -> dict:
    rule = read_yaml(path)
    if set(rule) != THRESHOLDS or not all(
        finite_number(value) and 0 <= value <= 1 for value in rule.values()
    ):
        raise ValueError("Quality Gate thresholds must be numbers in [0, 1]")
    return rule


def evaluate_gate(candidate: dict, baseline: dict, rule: dict, *, final: bool = True) -> dict:
    issues = []
    current = candidate.get("metrics", {})
    reference = baseline.get("metrics", {})
    if not compatible(baseline, candidate):
        issues.append("Protocole ou versions de calcul différents de la baseline.")
    if not valid_metrics(current.get("validation")):
        issues.append("Métriques de validation du candidat manquantes ou invalides.")
    if not valid_metrics(reference.get("validation")):
        issues.append("Métriques de validation de la baseline manquantes ou invalides.")
    if final and not valid_metrics(current.get("test")):
        issues.append("Métriques de test du candidat manquantes ou invalides.")
    if final and not valid_metrics(reference.get("test")):
        issues.append("Métriques de test de la baseline manquantes ou invalides.")
    if not issues:
        score = current["validation"]
        f1_change = score["f1"] - reference["validation"]["f1"]
        if score["f1"] < rule["min_f1"]:
            issues.append(f"F1 de validation {score['f1']:.4f} < {rule['min_f1']:.4f}.")
        if score["roc_auc"] < rule["min_roc_auc"]:
            issues.append(
                f"ROC-AUC de validation {score['roc_auc']:.4f} < {rule['min_roc_auc']:.4f}."
            )
        if f1_change < -rule["max_f1_drop"] - 1e-12:
            issues.append(f"Delta F1 validation {f1_change:+.4f} < {-rule['max_f1_drop']:+.4f}.")
    return {"status": "FAIL" if issues else "PASS", "issues": issues, "thresholds": rule}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--enforce", type=Path, required=True, metavar="GATE_JSON")
    args = parser.parse_args()
    try:
        verdict = read_json(args.enforce)
        print(verdict["status"])
        for issue in verdict["issues"]:
            print(f"- {issue}")
        sys.exit(0 if verdict["status"] == "PASS" and verdict["issues"] == [] else 1)
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"FAIL — résultat du Quality Gate indisponible ou invalide ({error})")


if __name__ == "__main__":
    main()
