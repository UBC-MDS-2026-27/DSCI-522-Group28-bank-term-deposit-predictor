from collections.abc import Sequence

import pandas as pd
from sklearn.metrics import f1_score, precision_score, recall_score


def compute_metrics(
    y_true: pd.Series | Sequence[str | int],
    y_pred: pd.Series | Sequence[str | int],
    pos_label: str | int = "yes",
) -> dict[str, float]:
    """Compute F1, precision, and recall for a binary positive class.

    Parameters
    ----------
    y_true : pd.Series | Sequence[str | int]
        Ground-truth target labels.
    y_pred : pd.Series | Sequence[str | int]
        Predicted target labels, matching the length of `y_true`.
    pos_label : str | int, default="yes"
        Label of the positive class used to score F1, precision, and recall.

    Returns
    -------
    dict[str, float]
        Dictionary with keys `"F1"`, `"Precision"`, and `"Recall"`.

    Raises
    ------
    ValueError
        If `y_true` or `y_pred` is empty, or if their lengths do not match.
    """
    if len(y_true) == 0 or len(y_pred) == 0:
        raise ValueError("y_true and y_pred cannot be empty.")
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have the same length.")

    return {
        "F1": float(f1_score(y_true, y_pred, pos_label=pos_label, zero_division=0)),
        "Precision": float(
            precision_score(y_true, y_pred, pos_label=pos_label, zero_division=0)
        ),
        "Recall": float(
            recall_score(y_true, y_pred, pos_label=pos_label, zero_division=0)
        ),
    }
