"""Clean raw bank marketing data and split it into train and test CSV files."""

import os
from pathlib import Path
import sys

import click
from sklearn.model_selection import train_test_split

# Allow importing sibling validation module whether run from repo root or scripts/
sys.path.append(os.path.dirname(__file__))
from validation import (
    load_and_validate_raw_csv,
    validate_raw_data,
    validate_training_correlations,
)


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

    type=click.FloatRange(
        min=0.0, 
        max=1.0, 
        min_open=True, 
        max_open=True,
    ),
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
    """Validate raw data, drop post-call duration column, stratify-split, and save CSVs."""
    out_dir.mkdir(parents=True, exist_ok=True)

    bank = load_and_validate_raw_csv(raw_data)
    bank = validate_raw_data(bank)
    click.echo("Raw data validation checks (1-9) passed.")

    bank_train, bank_test = train_test_split(
        bank.drop(columns=["duration"]),
        test_size=test_size,
        stratify=bank["y"],
        random_state=seed,
    )
    bank_train = validate_training_correlations(bank_train)
    click.echo("All data validation checks (1-11) passed; the data is valid.")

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
