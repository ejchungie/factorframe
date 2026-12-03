from datetime import datetime, timezone
import numpy as np
import pandas as pd
import pandera.pandas as pa
import pytest
from pandera.errors import SchemaError
from factorframe.backtest.backtest import Backtest
from factorframe.portfolio.factor_portfolio import FactorPortfolio
from factorframe.portfolio.weighting import WeightingType
from factorframe.portfolio.allocation_type import AllocationType
from factorframe.utils.timeframe import TimeFrame
from factorframe.utils.data_processor import DataProcessor

@pytest.fixture
def valid_factor_data():
    """Provides valid multi-date factor data."""
    data = pd.DataFrame({
        "date": [
            datetime(2026, 1, 1,tzinfo=timezone.utc), datetime(2026, 1, 1,tzinfo=timezone.utc)                 # Day 2: 1 asset
        ],
        "ticker": ["AAPL", "MSFT"],
        "factor": [10.0, 20.0]
    })
    return DataProcessor.to_utc_date(data)

@pytest.fixture
def valid_price_data():
    """Provides matching price data with columns: date, ticker, price."""
    data = pd.DataFrame({
        "date": [
            datetime(2026, 1, 1,tzinfo=timezone.utc), datetime(2026, 1, 1,tzinfo=timezone.utc),
            datetime(2026, 1, 2,tzinfo=timezone.utc),datetime(2026, 1, 2,tzinfo=timezone.utc)
        ],
        "ticker": ["AAPL", "MSFT", "AAPL", "MSFT"],
        "price": [150.0, 300.0, 152.0,310],
        "volume":[100,10,20,200]
    })
    return DataProcessor.to_utc_date(data)

def test_backtest_execute_cross_sectional_grouping(valid_factor_data, valid_price_data):
    """
    Verify that Backtest isolates calculations per date.
    Day 1 (2 assets) must equal 0.50 weight each.
    Day 2 (1 asset) must equal 1.0 weight.
    """
    portfolio = FactorPortfolio(TimeFrame.QUARTER, WeightingType.EQUAL,AllocationType.INDEXING)
    engine = Backtest(portfolio)
    
    # Execute now takes factor_df and prices_df
    result = engine.execute(valid_factor_data, valid_price_data)
    
    # Separate the output back by day to verify local grouping math
    day_1 = result[result["date"] == result["date"].min()]
    day_2 = result[result["date"] == result["date"].max()]
    
    assert result.index.size == 4
    # Day 1 Math (1 / 2 assets)
    assert len(day_1) == 2
    assert np.allclose(day_1["weight"], 0.50)
    assert np.isclose(day_1["weight"].sum(), 1.0)
    
    # Day 2 Math (1 asset)
    assert len(day_2) == 2
    assert np.allclose(day_2["weight"], 0.5)
    assert np.isclose(day_2["weight"].sum(), 1.0)

def test_backtest_schema_accepts_coercible_strings():
    """Verify Pandera safely coerces string dates and valid types in both DataFrames."""
    portfolio = FactorPortfolio(TimeFrame.QUARTER, WeightingType.EQUAL,AllocationType.INDEXING)
    engine = Backtest(portfolio)
    
    # Coercible factor data
    coercible_factors = pd.DataFrame({
        "date": [
            datetime(2026, 1, 1,tzinfo=timezone.utc), datetime(2026, 1, 1,tzinfo=timezone.utc)                 # Day 2: 1 asset
        ],
        "ticker": ["AAPL", "MSFT"],
        "factor": [10, 20]
    })
    
    # Coercible price data
    coercible_prices = pd.DataFrame({
        "date": [
            datetime(2026, 1, 1,tzinfo=timezone.utc), datetime(2026, 1, 1,tzinfo=timezone.utc)                 # Day 2: 1 asset
        ],
        "ticker": ["AAPL", "MSFT"],
        "price": [1, 2],
        "volume":[2,3]  # Int price should coerce to float
    })
    
    result = engine.execute(coercible_factors, coercible_prices)
    assert "weight" in result.columns


def test_backtest_schema_rejects_missing_columns(valid_factor_data):
    """Ensure a SchemaError is thrown if 'price' is missing from prices_df."""
    portfolio = FactorPortfolio(TimeFrame.QUARTER, WeightingType.EQUAL,AllocationType.INDEXING)
    engine = Backtest(portfolio)
    
    # Intentional omission of the 'price' column in prices_df
    invalid_prices = pd.DataFrame({
        "date": [
            datetime(2026, 1, 1,tzinfo=timezone.utc),                 # Day 2: 1 asset
        ],
        "ticker": ["AAPL"]
        # 'price' is missing
    })
    
    with pytest.raises(SchemaError, match="column 'price' not in dataframe"):
        engine.execute(valid_factor_data, invalid_prices)
        