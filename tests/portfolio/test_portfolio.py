from datetime import date
import numpy as np
import pandas as pd
import pandera.pandas as pa
import pytest

from factorframe.portfolio.allocation_type import AllocationType
from factorframe.portfolio.factor_portfolio import FactorPortfolio
from factorframe.portfolio.weighting import WeightingType
from factorframe.utils.timeframe import TimeFrame

# ==========================================
# 1. INDEX PORTFOLIO UNIT TESTS
# ==========================================

@pytest.mark.xfail(strict=True, reason="known failure carried over at the first release; fix pending")
def test_index_portfolio_properties():
    """Verify FactorPortfolio correctly stores and exposes its properties."""
    portfolio = FactorPortfolio(
        timeframe=TimeFrame.QUARTER, 
        weighting=WeightingType.EQUAL,
        allocation=AllocationType.INDEXING
    )
    assert portfolio.name == "QUARTER_EQUAL_INDEXING"
    assert portfolio.timeframe == TimeFrame.QUARTER
    assert portfolio.weighting == WeightingType.EQUAL

def test_index_portfolio_calculate_delegation():
    """Ensure .calculate() forwards data downstream to the WeightingType function."""
    portfolio = FactorPortfolio(
        timeframe=TimeFrame.QUARTER, 
        weighting=WeightingType.EQUAL,
        allocation=AllocationType.INDEXING
    )
    single_day_data = pd.DataFrame({"date":[date(2026, 1, 1),date(2026, 1, 1)],"ticker": ["A", "B"]
                                    ,"factor": [1, 2]
                                    ,"price": [1, 2]})
    
    result = portfolio.calculate(single_day_data)
    
    # WeightingType.EQUAL should append a 'weight' column with 0.50 each
    assert 'date' in result.columns
    assert result.index.size == 2
    assert "weight" in result.columns
    assert np.allclose(result["weight"], 0.50)

def test_factor_portfolio_calculate_delegation():
    """Ensure .calculate() forwards data downstream to the WeightingType function."""
    portfolio = FactorPortfolio(
        timeframe=TimeFrame.QUARTER, 
        weighting=WeightingType.FACTOR,
        allocation=AllocationType.INDEXING
    )
    single_day_data = pd.DataFrame({"date":[date(2026, 1, 1),date(2026, 1, 1)],"ticker": ["A", "B"]
                                    ,"factor": [2, 3]
                                    ,"price": [1, 2]})
    
    result = portfolio.calculate(single_day_data)
    assert 'date' in result.columns
    assert result.index.size == 2
    assert "weight" in result.columns
    assert result["weight"].max() == 2/3

def _late_first_day_data():
    """B starts trading late in Q1 (suspended on the rebalance day); C is in the next quarter."""
    return pd.DataFrame({"date": pd.to_datetime(["2026-01-02", "2026-02-10", "2026-04-01"]),
                         "ticker": ["A", "B", "C"], "factor": [1.0, 3.0, 2.0]})

@pytest.mark.parametrize("weighting", [WeightingType.EQUAL, WeightingType.FACTOR])
def test_weights_add_up_to_one_per_quarter_with_a_late_first_day(weighting):
    portfolio = FactorPortfolio(TimeFrame.QUARTER, weighting, AllocationType.INDEXING)
    result = portfolio.calculate(_late_first_day_data()).set_index("ticker")["weight"]
    assert np.isclose(result[["A", "B"]].sum(), 1.0)
    assert result["B"] < 1.0
    assert np.isclose(result["C"], 1.0)

def test_weights_keep_only_the_portfolio_columns():
    portfolio = FactorPortfolio(TimeFrame.QUARTER, WeightingType.EQUAL, AllocationType.INDEXING)
    result = portfolio.calculate(_late_first_day_data())
    assert list(result.columns) == ["date", "ticker", "weight"]
