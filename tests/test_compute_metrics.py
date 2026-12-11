"""Tests for compute_metrics."""

import os
import sys

import pandas as pd
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.compute_metrics import compute_metrics


def test_compute_metrics_normal_mixed_predictions():
    """Standard binary Series inputs return expected F1, Precision, and Recall."""
    y_true = pd.Series(["yes", "no", "yes", "no"])
    y_pred = pd.Series(["yes", "yes", "no", "no"])

    scores = compute_metrics(y_true, y_pred)

    assert set(scores.keys()) == {"F1", "Precision", "Recall"}
    assert scores["Precision"] == pytest.approx(0.5)
    assert scores["Recall"] == pytest.approx(0.5)
    assert scores["F1"] == pytest.approx(0.5)


def test_compute_metrics_custom_pos_label_and_sequences():
    """Custom pos_label and list inputs are scored accurately."""
    y_true = [1, 0, 1, 1, 0]
    y_pred = [1, 0, 1, 0, 0]

    scores = compute_metrics(y_true, y_pred, pos_label=1)

    assert scores["Precision"] == pytest.approx(1.0)
    assert scores["Recall"] == pytest.approx(2 / 3)
    assert scores["F1"] == pytest.approx(0.8)


def test_compute_metrics_no_positive_predictions_edge_case():
    """All-negative predictions return 0.0 for all metrics without error."""
    y_true = pd.Series(["yes", "no", "yes"])
    y_pred = ["no", "no", "no"]

    scores = compute_metrics(y_true, y_pred)

    assert scores == {"F1": 0.0, "Precision": 0.0, "Recall": 0.0}


def test_compute_metrics_errors():
    """Empty inputs or mismatched lengths raise ValueError."""
    with pytest.raises(ValueError, match="empty"):
        compute_metrics(pd.Series([], dtype=object), [])

    with pytest.raises(ValueError, match="same length"):
        compute_metrics(pd.Series(["yes", "no"]), ["yes"])
