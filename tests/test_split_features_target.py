"""Tests for split_features_target."""

import os
import sys

import pandas as pd
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.split_features_target import split_features_target


def test_split_features_target_normal():
    """Standard DataFrame returns expected X and y shapes and values."""
    df = pd.DataFrame(
        {
            "age": [30, 45],
            "balance": [1000, 2500],
            "job": ["admin.", "technician"],
            "y": ["no", "yes"],
        }
    )
    X, y = split_features_target(df, ["age", "balance", "job"])

    assert list(X.columns) == ["age", "balance", "job"]
    assert X.shape == (2, 3)
    assert y.tolist() == ["no", "yes"]


def test_split_features_target_custom_target_and_subset():
    """Custom target_col and subset of columns are respected."""
    df = pd.DataFrame(
        {
            "age": [25, 50],
            "balance": [500, 3000],
            "extra": [1, 2],
            "subscribed": [0, 1],
        }
    )
    X, y = split_features_target(df, ["age"], target_col="subscribed")

    assert list(X.columns) == ["age"]
    assert y.name == "subscribed"
    assert y.tolist() == [0, 1]


def test_split_features_target_single_row_with_nan():
    """Single-row DataFrame with NaN predictor values works as an edge case."""
    df = pd.DataFrame({"age": [40], "job": [None], "y": ["yes"]})
    X, y = split_features_target(df, ["age", "job"])

    assert X.shape == (1, 2)
    assert pd.isna(X.loc[0, "job"])
    assert y.tolist() == ["yes"]


def test_split_features_target_errors():
    """Empty DataFrame or missing columns raise ValueError."""
    empty_df = pd.DataFrame(columns=["age", "y"])
    with pytest.raises(ValueError, match="empty"):
        split_features_target(empty_df, ["age"])

    df = pd.DataFrame({"age": [30], "y": ["no"]})
    with pytest.raises(ValueError, match="Missing required columns"):
        split_features_target(df, ["age", "balance"])
