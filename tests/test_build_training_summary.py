"""Tests for build_training_summary."""

import os
import sys

import pandas as pd
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.build_training_summary import build_training_summary


def test_build_training_summary_normal_multiple_missing():
    """Mixed classes and multiple missing columns return sorted counts and percentages."""
    X = pd.DataFrame(
        {
            "age": [30, 45, 50, 28],
            "job": ["admin.", None, "student", "retired"],
            "poutcome": [None, None, None, "success"],
        }
    )
    y = pd.Series(["yes", "no", "no", "no"])

    summary = build_training_summary(X, y)

    assert list(summary.columns) == ["Measure", "Count", "Percent of training rows"]
    assert summary["Measure"].tolist() == [
        "Subscribed (yes)",
        "Did not subscribe (no)",
        "Missing poutcome",
        "Missing job",
    ]
    assert summary["Count"].tolist() == [1, 3, 3, 1]
    assert summary["Percent of training rows"].tolist() == [25.0, 75.0, 75.0, 25.0]


def test_build_training_summary_normal_rounding():
    """Percentages are rounded to one decimal place for uneven group sizes."""
    X = pd.DataFrame({"age": [25, 40, 60], "education": ["primary", None, "tertiary"]})
    y = pd.Series(["yes", "no", "no"])

    summary = build_training_summary(X, y)

    assert summary["Count"].tolist() == [1, 2, 1]
    assert summary["Percent of training rows"].tolist() == [33.3, 66.7, 33.3]


def test_build_training_summary_edge_no_missing_values():
    """When X has no missing values, only the two subscription rows are returned."""
    X = pd.DataFrame({"age": [30, 45], "job": ["admin.", "technician"]})
    y = pd.Series(["yes", "no"])

    summary = build_training_summary(X, y)

    assert summary["Measure"].tolist() == ["Subscribed (yes)", "Did not subscribe (no)"]
    assert summary["Count"].tolist() == [1, 1]
    assert summary["Percent of training rows"].tolist() == [50.0, 50.0]


def test_build_training_summary_errors():
    """Empty inputs, mismatched lengths, or invalid labels raise ValueError."""
    with pytest.raises(ValueError, match="empty"):
        build_training_summary(
            pd.DataFrame(columns=["age"]), pd.Series([], dtype=object)
        )

    with pytest.raises(ValueError, match="same length"):
        build_training_summary(pd.DataFrame({"age": [30, 45]}), pd.Series(["yes"]))

    with pytest.raises(ValueError, match="'yes' and 'no'"):
        build_training_summary(
            pd.DataFrame({"age": [30, 45]}), pd.Series(["yes", "maybe"])
        )
