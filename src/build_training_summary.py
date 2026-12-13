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
    pass