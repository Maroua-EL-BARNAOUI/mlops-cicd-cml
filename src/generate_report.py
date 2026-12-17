"""Finalize the validation winner and produce a Markdown report and evidence bundle."""

import argparse
import os
from pathlib import Path

from src.aggregate_results import aggregate, matrix_figures, write_history
from src.compare import comparison, comparison_figures, load_baseline
from src.config import Config, read_yaml
from src.data import write_json
from src.quality_gate import evaluate_gate, load_thresholds
from src.train import commit_sha, run

PLOTS = {
    "heatmap": "F1 des configurations sur la validation",
    "cost": "F1 et coût de calcul",
    "scores": "Comparaison des scores du test",
    "times": "Comparaison des temps",
    "confusion": "Matrice de confusion sur le test",
    "roc": "Courbe ROC sur le test",
    "precision-recall": "Courbe précision-rappel sur le test",
    "importance": "Importance des variables",
}


def table(rows: list[dict]) -> list[str]:
    return [
        "| Métrique | Baseline | Random Forest | Delta | Statut |",
        "|---|---:|---:|---:|---|",
    ] + [
        f"| {row['label']} | {row['baseline']:.6f} | {row['candidate']:.6f} | "
        f"{row['delta']:+.6f} | {row['status']} |"
        for row in rows
    ]


def write_report(
    output: Path,
    mode: str,
    branch: str,
    tests: str,
    gate: dict,
    *,
    comparison_rows=None,
    records=None,
    selected=None,
    baseline=None,
):
    branch = branch.replace("`", "").replace("\n", "")
    content = [
        "# Rapport expérimental P3",
        "",
        f"- Commit `{commit_sha()}` et branche `{branch}`",
        f"- Matrice **{mode}** · Tests logiciels **{tests}**",
        f"- Quality Gate **{gate['status']}**",
    ]
    if run_id := os.getenv("GITHUB_RUN_ID"):
        link = f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}"
        content.append(f"- [Exécution et artefacts]({link}/actions/runs/{run_id})")
    if selected:
        config = selected["config"]
        settings = ", ".join(f"{key}={value}" for key, value in config["params"].items())
        content.extend(
            [
                f"- Sélection `{selected['experiment_id']}`, graine {config['seed']}, {settings}",
                f"- Référence Logistic Regression · commit `{baseline['commit_sha']}`",
                "",
                "## Comparaison avec la baseline",
                "",
            ]
        )
        for partition, title in (("validation", "Validation"), ("test", "Test final")):
            content.extend([f"### {title}", "", *table(comparison_rows[partition]), ""])
        content.extend(
            [
                "La classe positive est maligne (1). Les temps du lot dépendent de l'environnement.",
                "",
                "## Classement sur la validation",
                "",
                "| Rang | Configuration | F1 | ROC-AUC | Entraînement (ms) | Gate validation |",
                "|---:|---|---:|---:|---:|---|",
            ]
        )
        for rank, record in enumerate(records, 1):
            m = record["metrics"]["validation"]
            content.append(
                f"| {rank} | `{record['experiment_id']}` | {m['f1']:.4f} | "
                f"{m['roc_auc']:.4f} | {1e3 * m['train_seconds']:.1f} | "
                f"{record['quality_gate']} |"
            )
    content.extend(["", "## Conclusion", ""])
    if gate["status"] == "PASS":
        content.append("Les critères de validation et de traçabilité sont satisfaits.")
    else:
        content.extend(["La configuration est rejetée pour les raisons suivantes.", ""])
        content.extend(f"- {reason}" for reason in gate["issues"])
    names = [name for name in PLOTS if (output / "figures" / f"{name}.png").is_file()]
    if names and selected:
        content.extend(["", "## Figures", ""])
        for name in names:
            content.extend([f"![{PLOTS[name]}](figures/{name}.png)", ""])
    output.mkdir(parents=True, exist_ok=True)
    (output / "report.md").write_text("\n".join(content) + "\n", encoding="utf-8")
    write_json(output / "gate.json", gate)


def finalize(
    config: Config,
    mode: str,
    source: Path,
    output: Path,
    reference: Path,
    rules: Path,
    branch: str,
    tests: str,
):
    thresholds = load_thresholds(rules)
    baseline = load_baseline(reference)
    records = aggregate(source, config, mode, baseline, thresholds, commit_sha())
    selected = run(Config.from_mapping(records[0]["config"]), output, final=True)
    for key in ("accuracy", "precision", "recall", "f1", "roc_auc"):
        if selected["metrics"]["validation"][key] != records[0]["metrics"]["validation"][key]:
            raise ValueError(f"Validation metric {key} differs after refitting")
    gate = evaluate_gate(selected, baseline, thresholds)
    selected["quality_gate"] = gate["status"]
    write_json(output / "result.json", selected)
    write_history(records, output, mode)
    comparisons = {
        part: comparison(baseline["metrics"][part], selected["metrics"][part])
        for part in ("validation", "test")
    }
    write_json(output / "comparison.json", comparisons)
    comparison_figures(baseline["metrics"]["test"], selected["metrics"]["test"], output / "figures")
    matrix_figures(records, output / "figures")
    write_report(
        output,
        mode,
        branch,
        tests,
        gate,
        comparison_rows=comparisons,
        records=records,
        selected=selected,
        baseline=baseline,
    )
    return gate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/experiment.yaml"))
    parser.add_argument("--rules", type=Path, default=Path("configs/quality_gate.yaml"))
    parser.add_argument("--baseline", type=Path, default=Path("baseline"))
    parser.add_argument("--matrix-dir", type=Path, default=Path("artifacts/matrix"))
    parser.add_argument("--output", type=Path, default=Path("reports/final"))
    parser.add_argument("--mode", choices=["quick", "full"], default="quick")
    parser.add_argument("--branch", default="local")
    parser.add_argument("--tests", default="hors de cette exécution")
    args = parser.parse_args()
    try:
        config = Config.from_mapping(read_yaml(args.config))
        gate = finalize(
            config,
            args.mode,
            args.matrix_dir,
            args.output,
            args.baseline,
            args.rules,
            args.branch,
            args.tests,
        )
    except (KeyError, OSError, TypeError, ValueError) as error:
        gate = {"status": "FAIL", "issues": [str(error)], "thresholds": {}}
        write_report(args.output, args.mode, args.branch, args.tests, gate)
    print(f"Quality Gate {gate['status']} · {args.output / 'report.md'}")


if __name__ == "__main__":
    main()
