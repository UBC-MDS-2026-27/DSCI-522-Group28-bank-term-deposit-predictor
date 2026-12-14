"""Validate the raw bank marketing data and training feature correlations.

Runs the 11 data validation checks on the UCI Bank Marketing dataset. 
Failed raw data checks (1-9) stop execution with an error, while failed
training correlation checks (10-11) issue warnings without stopping
the workflow.

The checks are numbered as in the data validation checklist:
https://ubc-dsci.github.io/reproducible-and-trustworthy-workflows-for-data-science/lectures/data-validation.html#data-validation-checklist
"""

import warnings
from pathlib import Path

import click
import pandas as pd
import pandera.pandas as pa
from sklearn.model_selection import train_test_split

# The lowest and highest believable value of each numeric measurement.
# Values outside these bounds indicate anomalies (e.g., corrupted entries).
VALUE_RANGES: dict[str, tuple[int, int]] = {
    "age": (18, 100),
    "balance": (-10000, 150000),
    "day_of_week": (1, 31),
    "duration": (0, 10000),
    "campaign": (1, 100),
    "pdays": (-1, 1000),
    "previous": (0, 300),
}

# Expected category levels for each categorical column.
CATEGORICAL_LEVELS: dict[str, list[str]] = {
    "job": [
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
    "marital": ["married", "single", "divorced"],
    "education": ["primary", "secondary", "tertiary"],
    "default": ["no", "yes"],
    "housing": ["no", "yes"],
    "loan": ["no", "yes"],
    "contact": ["cellular", "telephone"],
    "month": [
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
    ],
    "poutcome": ["failure", "other", "success"],
    "y": ["no", "yes"],
}

# Maximum allowed missingness for nullable categorical columns.
MISSING_THRESHOLDS: dict[str, float] = {
    # Baseline missingness is ~0.6%; 1% cap catches unexpected data corruption
    "job": 0.01,
    # Baseline missingness is ~4.1%; 5% cap allows normal "unknown" entries
    "education": 0.05,
    # Baseline missingness is ~28.8%; 30% cap allows expected missing contact info
    "contact": 0.30,
    # Baseline missingness is ~81.7% (most clients had no prior campaign); 85% cap flags anomalous drops
    "poutcome": 0.85,
}

# Numeric features retained after dropping post-call 'duration'
NUMERIC_FEATURES = [
    "age",
    "balance",
    "day_of_week",
    "campaign",
    "pdays",
    "previous",
]

# Expected proportion range for the positive target class ('yes')
MIN_TARGET_SHARE = 0.05
MAX_TARGET_SHARE = 0.25

# A numeric feature strongly correlated with the target suggests a data leak
MAX_TARGET_CORRELATION = 0.5
# A pair of numeric features this similar suggests redundant or copied columns
MAX_FEATURE_CORRELATION = 0.85


def _categorical_column(
    allowed_levels: list[str],
    nullable: bool = False,
    extra_checks: list[pa.Check] | None = None,
    threshold: float = 0.0,
) -> pa.Column:
    """Build a Pandera Column enforcing allowed levels, >1 unique value, and missingness."""
    checks = [
        # check 8: correct category levels (only documented values are allowed)
        pa.Check.isin(allowed_levels),
        # check 8: ensure the categorical column is not constant (has >1 unique level)
        pa.Check(
            lambda s: s.dropna().nunique() > 1,
            error="Categorical column must contain more than one unique level.",
        ),
        # check 4: missing values not beyond the expected threshold
        pa.Check(
            lambda s: s.isna().mean() <= threshold,
            element_wise=False,
            # otherwise pandera drops missing values before computing the mean
            ignore_na=False,
            error=f"Missingness exceeds the expected threshold of {threshold:.0%}.",
        ),
    ]
    if extra_checks:
        checks.extend(extra_checks)
    # check 5: correct data types (categorical columns must be strings)
    return pa.Column(str, nullable=nullable, checks=checks)


def load_and_validate_raw_csv(raw_data: Path) -> pd.DataFrame:
    """Load the raw CSV file and verify file format and non-empty contents."""
    # check 1: correct file format (must be a readable .csv file)
    if raw_data.suffix.lower() != ".csv":
        raise click.ClickException(f"Expected a .csv file, but got {raw_data}.")

    try:
        df = pd.read_csv(raw_data)
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as e:
        raise click.ClickException(f"{raw_data} is not a valid CSV file: {e}")

    # check 3: no empty dataset (file must contain at least one observation)
    if df.empty:
        raise click.ClickException("The raw dataset is empty.")

    return df


def validate_raw_data(df: pd.DataFrame) -> pd.DataFrame:
    """Validate raw bank marketing data and raise ClickException on schema failure."""
    # check 9: target follows the expected distribution
    target_distribution_check = pa.Check(
        lambda s: MIN_TARGET_SHARE <= (s == "yes").mean() <= MAX_TARGET_SHARE,
        error=(
            "Target 'y' positive class proportion is outside the "
            f"expected [{MIN_TARGET_SHARE}, {MAX_TARGET_SHARE}] range."
        ),
    )

    columns: dict[str, pa.Column] = {
        # check 5: correct data types (numeric columns must be integers)
        # check 7: no outlier or anomalous values (within documented bounds)
        feature: pa.Column(int, checks=pa.Check.in_range(low, high))
        for feature, (low, high) in VALUE_RANGES.items()
    }

    for col, levels in CATEGORICAL_LEVELS.items():
        threshold = MISSING_THRESHOLDS.get(col, 0.0)
        nullable = col in MISSING_THRESHOLDS
        extra_checks = [target_distribution_check] if col == "y" else None
        columns[col] = _categorical_column(
            levels,
            nullable=nullable,
            extra_checks=extra_checks,
            threshold=threshold,
        )

    raw_schema = pa.DataFrameSchema(
        columns=columns,
        # check 2: correct column names (no missing, extra, or duplicate column names)
        strict=True,
        unique_column_names=True,
        checks=[
            # check 3: no empty observations (rows where every column is missing)
            pa.Check(
                lambda data: ~data.isna().all(axis="columns"),
                ignore_na=False,
                error="Empty observations found in the raw dataset.",
            ),
            # check 6: no duplicate observations (exact duplicate rows)
            pa.Check(
                lambda data: not data.duplicated().any(),
                error="Raw dataset contains duplicate observations.",
            ),
        ],
    )

    # lazy=True: run all checks and report every failure, not only the first
    try:
        return raw_schema.validate(df, lazy=True)
    except pa.errors.SchemaErrors as e:
        failures = e.failure_cases[["column", "check", "failure_case", "index"]]
        raise click.ClickException(
            f"The raw data failed validation:\n{failures.to_string(index=False)}"
        )


def validate_training_correlations(df: pd.DataFrame) -> pd.DataFrame:
    """Validate target-feature and feature-feature correlations on training data only."""

    # check 10: no anomalous correlations between target and numeric features
    def _no_anomalous_target_corr(data: pd.DataFrame) -> bool:
        y_binary = (data["y"] == "yes").astype(int)
        corrs = data[NUMERIC_FEATURES].corrwith(y_binary).abs()
        return bool((corrs <= MAX_TARGET_CORRELATION).all())

    # check 11: no anomalous correlations between numeric features
    def _no_anomalous_feature_corr(data: pd.DataFrame) -> bool:
        corr_matrix = data[NUMERIC_FEATURES].corr().abs()
        for i in range(len(NUMERIC_FEATURES)):
            for j in range(i + 1, len(NUMERIC_FEATURES)):
                if corr_matrix.iloc[i, j] > MAX_FEATURE_CORRELATION:
                    return False
        return True

    corr_schema = pa.DataFrameSchema(
        checks=[
            pa.Check(
                _no_anomalous_target_corr,
                error=(
                    f"Anomalous correlation (|r| > {MAX_TARGET_CORRELATION}) "
                    "detected between target 'y' and numeric features."
                ),
            ),
            pa.Check(
                _no_anomalous_feature_corr,
                error=(
                    f"Anomalous correlation (|r| > {MAX_FEATURE_CORRELATION}) "
                    "detected between numeric features."
                ),
            ),
        ]
    )

    try:
        return corr_schema.validate(df, lazy=True)
    except pa.errors.SchemaErrors as e:
        failures = e.failure_cases[["column", "check", "failure_case", "index"]]
        warning_msg = (
            "Warning: high correlation detected in training data (continuing):\n"
            f"{failures.to_string(index=False)}"
        )
        warnings.warn(warning_msg, UserWarning, stacklevel=2)
        click.echo(warning_msg, err=True)
        return df


@click.command()
@click.option(
    "--raw-data",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=Path("data/raw/bank_marketing.csv"),
    show_default=True,
    help="Path to the raw bank marketing CSV file.",
)
@click.option(
    "--test-size",
    type=click.FloatRange(
        min=0.0,
        max=1.0,
        min_open=True,
        max_open=True,
    ),
    default=0.2,
    show_default=True,
    help="Proportion of rows to allocate to the test split for correlation checks.",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for reproducible stratified train/test splitting.",
)
def main(raw_data: Path, test_size: float, seed: int) -> None:
    """Run all raw data and training correlation validation checks."""
    bank = load_and_validate_raw_csv(raw_data)
    bank = validate_raw_data(bank)
    click.echo("Raw data validation checks (1-9) passed.")

    # Split before correlation checks so we do not inspect test data
    bank_train, _ = train_test_split(
        bank.drop(columns=["duration"]),
        test_size=test_size,
        stratify=bank["y"],
        random_state=seed,
    )
    validate_training_correlations(bank_train)
    click.echo("Training correlation validation checks (10-11) passed.")
    click.echo("All data validation checks (1-11) passed; the data is valid.")


if __name__ == "__main__":
    main()
