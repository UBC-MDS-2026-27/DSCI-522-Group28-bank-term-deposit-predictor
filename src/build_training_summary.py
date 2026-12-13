import pandas as pd


def build_training_summary(X: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
    """Summarize target class counts and missing predictor counts for training data.

    Parameters
    ----------
    X : pd.DataFrame
        Training predictor features.
    y : pd.Series
        Training target labels containing only `"yes"` and `"no"`.

    Returns
    -------
    pd.DataFrame
        Summary table with columns "Measure", "Count", and
        "Percent of training rows". Lists subscription class counts first,
        followed by any predictor columns with missing values sorted in
        descending order of missing count.

    Raises
    ------
    TypeError
        If `X` is not a pandas DataFrame or `y` is not a pandas Series.
    ValueError
        If `X` or `y` is empty, their lengths do not match, or `y` contains
        missing values or labels other than `"yes"` and `"no"`.
    """
    if not isinstance(X, pd.DataFrame):
        raise TypeError("X must be a pandas DataFrame.")
    if not isinstance(y, pd.Series):
        raise TypeError("y must be a pandas Series.")
    if X.empty or y.empty:
        raise ValueError("X and y cannot be empty.")
    if len(X) != len(y):
        raise ValueError("X and y must have the same length.")
    if y.isna().any() or not y.isin(["yes", "no"]).all():
        raise ValueError("y must contain only 'yes' and 'no' labels.")

    class_counts = y.value_counts().reindex(["yes", "no"], fill_value=0)
    subscription_counts = class_counts.rename(
        index={"yes": "Subscribed (yes)", "no": "Did not subscribe (no)"}
    )

    missing_counts = X.isna().sum()
    missing_counts = missing_counts[missing_counts.gt(0)].sort_values(ascending=False)
    missing_counts.index = "Missing " + missing_counts.index

    training_summary = (
        pd.concat([subscription_counts, missing_counts]).rename("Count").to_frame()
    )
    training_summary.index.name = "Measure"
    training_summary["Percent of training rows"] = (
        training_summary["Count"].div(len(y)).mul(100).round(1)
    )

    return training_summary.reset_index()
