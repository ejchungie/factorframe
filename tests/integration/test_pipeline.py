from datetime import date
import numpy as np
import pandas as pd
import pytest
from factorframe.backtest.backtest import Backtest
from factorframe.portfolio.factor_portfolio import FactorPortfolio
from factorframe.metric.metric import MetricType, Metrics
from factorframe.utils.data_processor import DataProcessor
from factorframe.portfolio.weighting import WeightingType
from factorframe.portfolio.allocation_type import AllocationType
from factorframe.utils.timeframe import TimeFrame

@pytest.fixture
def raw_quarterly_factors():
    """
    Simulates fundamental factor data updated once at the start of the quarter.
    - Dates are unparsed strings mapping to the same effective UTC day.
    """
    data = pd.DataFrame({
        "date": [
            "2026-01-02", 
            "2026-01-02"
        ],
        "ticker": ["AAPL", "MSFT"],
        "factor": [1.0, 1.0]
    })
    return DataProcessor.to_utc_date(data)


@pytest.fixture
def raw_daily_market_feed():
    """
    Simulates a raw market price feed spanning multiple days.
    - Day 1: Base prices ($100 and $200).
    - Day 2: AAPL rises 10% ($110), MSFT drops 10% ($180) -> Net Return = 0%.
    - Day 3: AAPL drops 20% ($88), MSFT flat ($180) -> Net Return = -10%.
    """
    data = pd.DataFrame({
        "date": [
            "2026-01-02", "2026-01-02",  
            "2026-01-03", "2026-01-03",  
            "2026-01-04", "2026-01-04"   
        ],
        "ticker": ["AAPL", "MSFT", "AAPL", "MSFT", "AAPL", "MSFT"],
        "price": [100.0, 200.0, 110.0, 180.0, 88.0, 180.0],
        "volume": [100.0, 200.0, 110.0, 180.0, 88.0, 180.0]
    })
    return DataProcessor.to_utc_date(data)

def test_end_to_end_backtest_pipeline(raw_daily_market_feed,raw_quarterly_factors):
    """
    INTEGRATION TEST: Verifies that data smoothly cycles through the entire ecosystem:
    DataProcessor -> FactorPortfolio -> Backtest Engine -> PerformanceMetrics.
    """

    raw_factors = raw_quarterly_factors[["date", "ticker", "factor"]].copy()
    raw_prices = raw_daily_market_feed[["date", "ticker", "price","volume"]].copy()

    # Convert mixed timezone string columns to standardized clean UTC date objects
    cleaned_factors = DataProcessor.to_utc_date(raw_factors, date_column="date")
    cleaned_prices = DataProcessor.to_utc_date(raw_prices, date_column="date")
    
    # Validate alignments are preserved through processing
    assert len(cleaned_factors) == 2
    assert len(cleaned_prices) == 6

    portfolio = FactorPortfolio(
        timeframe=TimeFrame.QUARTER, 
        weighting=WeightingType.EQUAL,
        allocation=AllocationType.INDEXING     
    )
    
    # Mount portfolio rules inside our general universal execution engine
    recommendations = portfolio.calculate(cleaned_factors)
    engine = Backtest(portfolio)
    backtest_output = engine.execute(cleaned_factors, cleaned_prices)
    
    assert "weight" in backtest_output.columns
    assert "weight" in recommendations.columns
    assert backtest_output.index.size == 6
    assert np.allclose(backtest_output["weight"], 0.50)
    
    if "close" in backtest_output.columns:
        performance_ready_df = backtest_output.rename(columns={"close": "price"})
    else:
        performance_ready_df = backtest_output
    total_return = Metrics(MetricType.TOTAL_RETURN).calculate(performance_ready_df)
    volatility = Metrics(MetricType.ANNUALIZED_VOLATILITY).calculate(performance_ready_df)
    sharpe = Metrics(MetricType.SHARPE_RATIO).calculate(performance_ready_df)
    max_drawdown = Metrics(MetricType.MAX_DRAWDOWN).calculate(performance_ready_df)

    assert isinstance(total_return, float)
    assert isinstance(volatility, float)
    assert isinstance(sharpe, float)
    assert isinstance(max_drawdown, float)
    assert np.isclose(total_return, -0.10)
    assert np.isclose(max_drawdown, -0.10)


# --- FinancialsDataSchema: the seven optional statement columns ---
from pandera.errors import SchemaError, SchemaErrors
from factorframe.data_definitions.financials import FinancialsDataSchema, generate_financial_dummy_data

OPTIONAL_COLUMNS = [
    "revenue", "operating_income", "cash", "current_assets",
    "current_liabilities", "capex", "depreciation_amortization",
]


@pytest.fixture
def small_financials():
    return generate_financial_dummy_data(num_tickers=2, num_years=1)


def test_financials_pass_with_optional_columns(small_financials):
    assert set(OPTIONAL_COLUMNS) <= set(small_financials.columns)
    FinancialsDataSchema.validate(small_financials)


def test_financials_pass_without_optional_columns(small_financials):
    FinancialsDataSchema.validate(small_financials.drop(columns=OPTIONAL_COLUMNS))


def test_financials_pass_with_some_optional_columns_empty(small_financials):
    data = small_financials.drop(columns=["capex", "cash"])
    data.loc[0, "revenue"] = np.nan
    data["current_assets"] = None
    FinancialsDataSchema.validate(data)


def test_financials_reject_non_numeric_optional_column(small_financials):
    data = small_financials.astype({"revenue": object})
    data.loc[0, "revenue"] = "n/a"
    with pytest.raises((SchemaError, SchemaErrors)):
        FinancialsDataSchema.validate(data)
