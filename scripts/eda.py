"""Generate exploratory summary tables and figures from the training data."""

from pathlib import Path

import click
import matplotlib.pyplot as plt
import pandas as pd
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.split_features_target import split_features_target


@click.command()
@click.option(
    "--training-data",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=Path("data/processed/bank_train.csv"),
    show_default=True,
    help="Path to the processed training CSV file.",
)
@click.option(
    "--out-dir",
    type=click.Path(file_okay=False, path_type=Path),
    default=Path("results"),
    show_default=True,
    help="Directory where EDA CSV tables and PNG figures will be saved.",
)
def main(training_data: Path, out_dir: Path) -> None:
    """Compute training summary tables and subscription-rate plot."""
    out_dir.mkdir(parents=True, exist_ok=True)
    bank_train = pd.read_csv(training_data)

    numeric_predictors = ["age", "balance", "pdays", "previous"]
    categorical_predictors = [
        "job",
        "marital",
        "education",
        "default",
        "housing",
        "loan",
        "poutcome",
    ]
    predictor_columns = numeric_predictors + categorical_predictors
    X_train, y_train = split_features_target(bank_train, predictor_columns)

    # 1. Training summary table (class counts + missing predictor counts)
    class_counts = y_train.value_counts().reindex(["yes", "no"], fill_value=0)
    subscription_counts = class_counts.rename(
        index={"yes": "Subscribed (yes)", "no": "Did not subscribe (no)"}
    )

    missing_counts = X_train.isna().sum()
    missing_counts = missing_counts[missing_counts.gt(0)].sort_values(ascending=False)
    missing_counts.index = "Missing " + missing_counts.index

    training_summary = (
        pd.concat([subscription_counts, missing_counts]).rename("Count").to_frame()
    )
    training_summary.index.name = "Measure"
    training_summary["Percent of training rows"] = (
        training_summary["Count"].div(len(y_train)).mul(100).round(1)
    )
    training_summary.reset_index().to_csv(out_dir / "training_summary.csv", index=False)

    # 2. Subscription rates by previous campaign contact (bar chart)
    prior_contact = (
        bank_train["previous"]
        .gt(0)
        .map({False: "No prior contact", True: "Prior contact"})
    )
    subscription_rates = (
        bank_train["y"].eq("yes").groupby(prior_contact).mean().mul(100)
    )

    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(subscription_rates.index, subscription_rates.values)
    ax.bar_label(bars, fmt="%.1f%%", padding=3)
    ax.set_xlabel("Previous campaign contact")
    ax.set_ylabel("Clients who subscribed (%)")
    ax.set_ylim(0, subscription_rates.max() * 1.2)
    fig.tight_layout()
    fig.savefig(out_dir / "training_subscription.png", dpi=300)
    plt.close(fig)

    # 3. Scalar metrics for inline text in the report
    majority_label = y_train.value_counts().idxmax()
    eda_metrics = pd.DataFrame(
        [
            {
                "training_rows": len(y_train),
                "training_subscribers": int(class_counts["yes"]),
                "training_subscription_rate": class_counts["yes"] / len(y_train),
                "baseline_training_accuracy": (
                    class_counts[majority_label] / len(y_train)
                ),
                "prior_contact_rate": float(subscription_rates["Prior contact"]),
                "no_prior_contact_rate": float(subscription_rates["No prior contact"]),
            }
        ]
    )
    eda_metrics.to_csv(out_dir / "eda_metrics.csv", index=False)

    click.echo(f"Saved EDA outputs to {out_dir}")


if __name__ == "__main__":
    main()
