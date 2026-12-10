import pandas as pd


def split_features_target(
    df: pd.DataFrame,
    feature_cols: list[str],
    target_col: str = "y",
) -> tuple[pd.DataFrame, pd.Series]:
    """Extract predictor features and target series from a DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        Input dataset containing predictors and the target column.
    feature_cols : list[str]
        Names of the predictor columns to include in X.
    target_col : str, default="y"
        Name of the target column to extract as y.

    Returns
    -------
    tuple[pd.DataFrame, pd.Series]
        A tuple (X, y) containing copies of the predictor DataFrame and target Series.

    Raises
    ------
    ValueError
        If `df` is empty, `feature_cols` is empty, or required columns are missing.
    """
    if df.empty:
        raise ValueError("Input DataFrame cannot be empty.")
    if not feature_cols:
        raise ValueError("feature_cols cannot be empty.")

    missing_cols = [col for col in [*feature_cols, target_col] if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    return df[feature_cols].copy(), df[target_col].copy()
