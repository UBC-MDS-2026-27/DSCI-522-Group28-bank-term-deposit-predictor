"""Fit the logistic regression pipeline and evaluate it on the test set."""

from pathlib import Path
import pickle

import click
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import os
import sys
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    confusion_matrix,
    f1_score,
    make_scorer,
)
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedKFold, TunedThresholdClassifierCV
from sklearn.preprocessing import OneHotEncoder, StandardScaler

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.compute_metrics import compute_metrics
from src.split_features_target import split_features_target


@click.command()
@click.option(
    "--train-data",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=Path("data/processed/bank_train.csv"),
    show_default=True,
    help="Path to the processed training CSV file.",
)
@click.option(
    "--test-data",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=Path("data/processed/bank_test.csv"),
    show_default=True,
    help="Path to the processed test CSV file.",
)
@click.option(
    "--out-dir",
    type=click.Path(file_okay=False, path_type=Path),
    default=Path("results"),
    show_default=True,
    help="Directory where the model, metrics CSVs, and confusion matrix PNG are saved.",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for reproducible model fitting.",
)
def main(train_data: Path, test_data: Path, out_dir: Path, seed: int) -> None:
    """Fit logistic regression, compare with baseline, and save test results."""
    out_dir.mkdir(parents=True, exist_ok=True)
    bank_train = pd.read_csv(train_data)
    bank_test = pd.read_csv(test_data)

    numeric_predictors = ["age", "balance", "previous"]
    categorical_predictors = [
        "job",
        "marital",
        "education",
        "default",
        "housing",
        "loan",
        "poutcome",
    ]
    predictor_columns = numeric_predictors + ["pdays"] + categorical_predictors

    X_train, y_train = split_features_target(bank_train, predictor_columns)
    X_test, y_test = split_features_target(bank_test, predictor_columns)

    # Separate pdays == -1 ("not previously contacted") from actual elapsed days
    for X in (X_train, X_test):
        X["previously_contacted"] = (X["pdays"] != -1).astype(int)
        X["pdays"] = X["pdays"].astype(float).mask(X["pdays"] == -1, np.nan)

    pdays_preprocessor = make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
    )
    categorical_preprocessor = make_pipeline(
        SimpleImputer(strategy="constant", fill_value="missing"),
        OneHotEncoder(handle_unknown="ignore"),
    )
    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), numeric_predictors),
            ("pdays", pdays_preprocessor, ["pdays"]),
            ("indicator", "passthrough", ["previously_contacted"]),
            ("categorical", categorical_preprocessor, categorical_predictors),
        ]
    )
    base_model = make_pipeline(
        preprocessor,
        LogisticRegression(max_iter=1000, random_state=seed),
    )
    f1_pos_scorer = make_scorer(f1_score, pos_label="yes", zero_division=0)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    model = TunedThresholdClassifierCV(
        estimator=base_model,
        scoring=f1_pos_scorer,
        response_method="predict_proba",
        cv=cv,
        random_state=seed,
    )
    model.fit(X_train, y_train)

    with open(out_dir / "bank_model.pickle", "wb") as f:
        pickle.dump(model, f)

    majority_label = y_train.value_counts().idxmax()
    baseline_predictions = [majority_label] * len(y_test)
    model_predictions = model.predict(X_test)

    baseline_scores = compute_metrics(y_test, baseline_predictions)
    model_scores = compute_metrics(y_test, model_predictions)

    test_results = pd.DataFrame(
        [baseline_scores, model_scores],
        index=pd.Index(
            ["Majority-class baseline", "Logistic regression"], name="Model"
        ),
    ).round(3)
    test_results.reset_index().to_csv(out_dir / "test_performance.csv", index=False)

    class_labels = ["no", "yes"]
    test_confusion = confusion_matrix(y_test, model_predictions, labels=class_labels)
    _, _, missed_subscribers, identified_subscribers = test_confusion.ravel()
    actual_subscribers = int(identified_subscribers + missed_subscribers)
    missed_subscription_rate = 1 - model_scores["Recall"]

    test_metrics = pd.DataFrame(
        [
            {
                "identified_subscribers": int(identified_subscribers),
                "missed_subscribers": int(missed_subscribers),
                "actual_subscribers": actual_subscribers,
                "missed_subscription_rate": missed_subscription_rate,
                "best_threshold": float(model.best_threshold_),
            }
        ]
    )
    test_metrics.to_csv(out_dir / "test_metrics.csv", index=False)

    disp = ConfusionMatrixDisplay(
        confusion_matrix=test_confusion,
        display_labels=["No subscription", "Subscription"],
    )
    disp.plot(cmap="Blues", colorbar=False)
    plt.tight_layout()
    plt.savefig(out_dir / "test_confusion.png", dpi=300)
    plt.close()

    click.echo(
        f"Saved model (tuned threshold={model.best_threshold_:.3f}) and evaluation outputs to {out_dir}"
    )


if __name__ == "__main__":
    main()
