import pandas as pd
import pytest


from src.calculate_subscription_rates import calculate_subscription_rates


def test_subscription_rates_mixed_groups():
    """Test subscription rates for both contact groups."""
    data = pd.DataFrame(
        {"previous": [0, 0, 1, 2], "y": ["yes", "no", "yes", "yes"],}
    )
    result = calculate_subscription_rates(data)

    assert isinstance(result, pd.Series)
    assert len(result) == 2
    assert result["No prior contact"] == pytest.approx(50.0)
    assert result["Prior contact"] == pytest.approx(100.0)


def test_subscription_rates_different_group_sizes():
    """Test rates when contact groups have unequal sizes."""
    data = pd.DataFrame(
        {"previous": [0, 0, 0, 1, 2], "y": ["yes", "no", "no", "yes", "no"],}
    )

    result = calculate_subscription_rates(data)

    assert result["No prior contact"] == pytest.approx(100 / 3)
    assert result["Prior contact"] == pytest.approx(50.0)


def test_subscription_rates_single_group():
    """Test an edge case with no previously contacted clients."""
    data = pd.DataFrame(
        {"previous": [0, 0], "y": ["no", "no"],}
    )

    result = calculate_subscription_rates(data)

    assert len(result) == 1
    assert result["No prior contact"] == pytest.approx(0.0)


def test_subscription_rates_missing_column():
    """Test that missing required columns raise an error."""
    data = pd.DataFrame({"previous": [0, 1]})

    with pytest.raises(ValueError):
        calculate_subscription_rates(data)


def test_subscription_rates_wrong_input_type():
    """Test that non-DataFrame inputs raise an error."""
    with pytest.raises(TypeError):
        calculate_subscription_rates([0, 1, 2])


@pytest.mark.parametrize(
    "data",
    [
        pd.DataFrame({"previous": [], "y": []}),
        pd.DataFrame({"previous": [0], "y": ["unknown"]}),
        pd.DataFrame({"previous": [-1], "y": ["yes"]}),
        pd.DataFrame({"previous": [None], "y": ["yes"]}),
        pd.DataFrame({"previous": [0.5], "y": ["yes"]}),
        pd.DataFrame({"previous": ["one"], "y": ["yes"]}),
    ],
)
def test_subscription_rates_invalid_data(data):
    """Test that invalid data values raise an error."""
    with pytest.raises(ValueError):
        calculate_subscription_rates(data)