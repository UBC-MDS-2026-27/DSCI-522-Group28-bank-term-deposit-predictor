import pandas as pd

def calculate_subscription_rates(data: pd.DataFrame) -> pd.Series:
    """Calculate subscription rates by previous campaign contact.

    Parameters
    ----------
    data : pandas.DataFrame
        A DataFrame containing 'previous' and 'y' columns.
        'previous' represents the number of previous campaign
        contacts, and 'y' contains subscription labels ('yes' or 'no').

    Returns
    -------
    pandas.Series
        Subscription rates as percentages for clients with
        and without previous campaign contact.
        Only observed contact groups are returned.

    Raises
    ------
    TypeError
        If data is not a pandas DataFrame.
    ValueError
        If data is empty, required columns are missing,
        previous contact counts are invalid, or subscription
        labels are not 'yes' or 'no'.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame.")

    required_columns = {"previous", "y"}

    if not required_columns.issubset(data.columns):
        raise ValueError("data must contain 'previous' and 'y' columns.")

    if data.empty:
        raise ValueError("data must not be empty.")

    previous = data["previous"]

    if not pd.api.types.is_numeric_dtype(previous):
        raise ValueError("'previous' must contain numeric values.")

    if (
        previous.isna().any()
        or previous.lt(0).any()
        or previous.mod(1).ne(0).any()
    ):
        raise ValueError(
            "'previous' must contain non-negative integer counts."
        )

    if not data["y"].isin(["yes", "no"]).all():
        raise ValueError("'y' must contain only 'yes' or 'no'.")

    prior_contact = previous.gt(0).map(
        {False: "No prior contact", True: "Prior contact"}
    )

    subscription_rates = (
        data["y"]
        .eq("yes")
        .groupby(prior_contact)
        .mean()
        .mul(100)
    )

    return subscription_rates

