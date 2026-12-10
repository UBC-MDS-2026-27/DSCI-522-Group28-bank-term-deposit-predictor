"""Download the UCI Bank Marketing dataset and save it as a raw CSV file."""

from pathlib import Path

import click
import pandas as pd
from ucimlrepo import fetch_ucirepo


@click.command()
@click.option(
    "--dataset-id",
    type=int,
    default=222,
    show_default=True,
    help="UCI Machine Learning Repository dataset ID to download.",
)
@click.option(
    "--write-to",
    type=click.Path(dir_okay=False, path_type=Path),
    default=Path("data/raw/bank_marketing.csv"),
    show_default=True,
    help="File path where the downloaded raw CSV will be saved.",
)
def main(dataset_id: int, write_to: Path) -> None:
    """Fetch the dataset from UCI and write features and target to CSV."""
    write_to.parent.mkdir(parents=True, exist_ok=True)
    bank_marketing = fetch_ucirepo(id=dataset_id)
    bank = pd.concat(
        [bank_marketing.data.features, bank_marketing.data.targets],
        axis=1,
    )
    bank.to_csv(write_to, index=False)
    click.echo(f"Saved raw dataset ({len(bank)} rows) to {write_to}")


if __name__ == "__main__":
    main()
