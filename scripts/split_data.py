"""Clean raw bank marketing data and split it into train and test CSV files."""

from pathlib import Path

import click
import pandas as pd
import pandera.pandas as pa
from sklearn.model_selection import train_test_split


def _categorical_column(
    allowed_levels: list[str],
    nullable: bool = False,
    extra_checks: list[pa.Check] | None = None,
    threshold: float = 0.0,
) -> pa.Column:
    """Build a Pandera Column enforcing allowed category levels and >1 unique value."""
    checks = [
        pa.Check.isin(allowed_levels),
        pa.Check(
            lambda s: s.dropna().nunique() > 1,
            error="Categorical column must contain more than one unique level.",
        ),
        pa.Check(
            lambda s: s.isna().mean() <= threshold,
            element_wise=False,
            ignore_na=False,
            error=f"Missingness exceeds the expected threshold of {threshold:.0%}.",
        ),
    ]
    if extra_checks:
        checks.extend(extra_checks)
    return pa.Column(str, nullable=nullable, checks=checks)


def validate_raw_data(df: pd.DataFrame) -> pd.DataFrame:
    """Validate raw bank marketing data and raise SchemaErrors on failure."""
    raw_schema = pa.DataFrameSchema(
        columns={
            "age": pa.Column(int, checks=pa.Check.in_range(18, 100)),
            "job": _categorical_column(
                [
                    "admin.",
                    "blue-collar",
                    "entrepreneur",
                    "housemaid",
                    "management",
                    "retired",
                    "self-employed",
                    "services",
                    "student",
                    "technician",
                    "unemployed",
                ],
                nullable=True,
                # Baseline missingness is ~0.6%; 1% cap catches unexpected data corruption
                threshold=0.01,
            ),
            "marital": _categorical_column(["married", "single", "divorced"]),
            "education": _categorical_column(
                ["primary", "secondary", "tertiary"],
                nullable=True,
                # Baseline missingness is ~4.1%; 5% cap allows normal "unknown" entries
                threshold=0.05,
            ),
            "default": _categorical_column(["no", "yes"]),
            "balance": pa.Column(int, checks=pa.Check.in_range(-10000, 150000)),
            "housing": _categorical_column(["no", "yes"]),
            "loan": _categorical_column(["no", "yes"]),
            "contact": _categorical_column(
                ["cellular", "telephone"],
                nullable=True,
                # Baseline missingness is ~28.8%; 30% cap allows expected missing contact info
                threshold=0.30
            ),
            "day_of_week": pa.Column(int, checks=pa.Check.in_range(1, 31)),
            "month": _categorical_column(
                [
                    "jan",
                    "feb",
                    "mar",
                    "apr",
                    "may",
                    "jun",
                    "jul",
                    "aug",
                    "sep",
                    "oct",
                    "nov",
                    "dec",
                ]
            ),
            "duration": pa.Column(int, checks=pa.Check.in_range(0, 10000)),
            "campaign": pa.Column(int, checks=pa.Check.in_range(1, 100)),
            "pdays": pa.Column(int, checks=pa.Check.in_range(-1, 1000)),
            "previous": pa.Column(int, checks=pa.Check.in_range(0, 300)),
            "poutcome": _categorical_column(
                ["failure", "other", "success"],
                nullable=True,
                # Baseline missingness is ~81.7% (most clients had no prior campaign); 85% cap flags anomalous drops
                threshold=0.85
            ),
            "y": _categorical_column(
                ["no", "yes"],
                extra_checks=[
                    pa.Check(
                        lambda s: 0.05 <= (s == "yes").mean() <= 0.25,
                        error=(
                            "Target 'y' positive class proportion is outside the "
                            "expected [0.05, 0.25] range."
                        ),
                    )
                ],
            ),
        },
        strict=True,
        unique_column_names=True,
        checks=[
            pa.Check(
                lambda df: ~df.isna().all(axis="columns"),
                ignore_na=False,
                error="Empty observations found in the raw dataset.",
            ),
            pa.Check(
                lambda data: not data.duplicated().any(),
                error="Raw dataset contains duplicate observations.",
            ),
        ],
    )
    return raw_schema.validate(df, lazy=True)


def validate_training_correlations(df: pd.DataFrame) -> pd.DataFrame:
    """Validate target-feature and feature-feature correlations on training data only."""
    numeric_features = [
        "age",
        "balance",
        "day_of_week",
        "campaign",
        "pdays",
        "previous",
    ]

    def _no_anomalous_target_corr(data: pd.DataFrame) -> bool:
        y_binary = (data["y"] == "yes").astype(int)
        corrs = data[numeric_features].corrwith(y_binary).abs()
        return bool((corrs <= 0.5).all())

    def _no_anomalous_feature_corr(data: pd.DataFrame) -> bool:
        corr_matrix = data[numeric_features].corr().abs()
        for i in range(len(numeric_features)):
            for j in range(i + 1, len(numeric_features)):
                if corr_matrix.iloc[i, j] > 0.85:
                    return False
        return True

    corr_schema = pa.DataFrameSchema(
        checks=[
            pa.Check(
                _no_anomalous_target_corr,
                error="Anomalous correlation (|r| > 0.5) detected between target 'y' and numeric features.",
            ),
            pa.Check(
                _no_anomalous_feature_corr,
                error="Anomalous correlation (|r| > 0.85) detected between numeric features.",
            ),
        ]
    )
    return corr_schema.validate(df, lazy=True)


@click.command()
@click.option(
    "--raw-data",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=Path("data/raw/bank_marketing.csv"),
    show_default=True,
    help="Path to the raw bank marketing CSV file.",
)
@click.option(
    "--out-dir",
    type=click.Path(file_okay=False, path_type=Path),
    default=Path("data/processed"),
    show_default=True,
    help="Directory where bank_train.csv and bank_test.csv will be saved.",
)
@click.option(
    "--test-size",
    type=float,
    default=0.2,
    show_default=True,
    help="Proportion of rows to allocate to the test split.",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for reproducible stratified train/test splitting.",
)
def main(raw_data: Path, out_dir: Path, test_size: float, seed: int) -> None:
    """Drop post-call duration column, stratify-split on target, and save CSVs."""
    out_dir.mkdir(parents=True, exist_ok=True)

    if raw_data.suffix.lower() != ".csv":
        raise ValueError(f"{raw_data} is not a valid CSV file.")

    bank = pd.read_csv(raw_data)

    if bank.empty:
        raise ValueError("The raw dataset is empty.")

    bank = validate_raw_data(bank)

    click.echo("Raw data validation checks passed")

    bank_train, bank_test = train_test_split(
        bank.drop(columns=["duration"]),
        test_size=test_size,
        stratify=bank["y"],
        random_state=seed,
    )
    bank_train = validate_training_correlations(bank_train)

    train_path = out_dir / "bank_train.csv"
    test_path = out_dir / "bank_test.csv"
    bank_train.to_csv(train_path, index=False)
    bank_test.to_csv(test_path, index=False)
    click.echo(
        f"Saved train ({len(bank_train)} rows) to {train_path} "
        f"and test ({len(bank_test)} rows) to {test_path}"
    )


if __name__ == "__main__":
    main()
