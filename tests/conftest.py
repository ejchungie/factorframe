import pandas as pd
import pytest


@pytest.fixture
def two_ticker_composite_data():
    """Two tickers over 40 quarters: two factor columns and a `return` column."""
    dates = pd.date_range(start="2000-01-01", periods=40, freq="QS", tz="UTC")
    return pd.DataFrame({
        "date": dates.repeat(2),
        "ticker": ["AAPL", "MSFT"] * 40,
        "feature_1": [10.0, 20.0] * 40,
        "feature_2": [20.0, 40.0] * 40,
        "return": [0.001, 0.002] * 40,
    })
