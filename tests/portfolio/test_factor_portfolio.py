import numpy as np
import pandas as pd
import pytest

from factorframe.portfolio.allocations import AllocationType
from factorframe.portfolio.base_portfolio import BasePortfolio
from factorframe.portfolio.factor_portfolio import FactorPortfolio
from factorframe.portfolio.weighting import WeightingType
from factorframe.utils.data_processor import DataProcessor
from factorframe.utils.timeframe import TimeFrame


@pytest.fixture
def factors():
    """Four tickers on two days in Q1 2026 and one day in Q2; two sectors."""
    dates = ["2026-01-02"] * 4 + ["2026-01-05"] * 4 + ["2026-04-01"] * 4
    return pd.DataFrame({
        "date": pd.to_datetime(dates, utc=True),
        "ticker": ["A", "B", "C", "D"] * 3,
        "factor": [1.0, 2.0, 3.0, 4.0] * 3,
        "group": ["tech", "tech", "bank", "bank"] * 3,
    })


def test_base_portfolio_is_abstract():
    with pytest.raises(TypeError):
        BasePortfolio()


def test_settings_are_stored():
    portfolio = FactorPortfolio(TimeFrame.QUARTER, WeightingType.EQUAL, AllocationType.INDEXING)

    assert (portfolio.timeframe, portfolio.weighting, portfolio.allocation) == (
        TimeFrame.QUARTER, WeightingType.EQUAL, AllocationType.INDEXING)


def test_output_is_portfolio_schema(factors):
    result = FactorPortfolio(TimeFrame.QUARTER, WeightingType.EQUAL, AllocationType.INDEXING).calculate(factors)

    assert list(result.columns) == ["date", "ticker", "weight"]
    assert len(result) == len(factors)


def test_one_set_of_weights_per_rebalance_period(factors):
    """Both January days fall in Q1, so all 8 Q1 rows share one group; Q2's 4 rows are another."""
    result = FactorPortfolio(TimeFrame.QUARTER, WeightingType.EQUAL, AllocationType.INDEXING).calculate(factors)

    assert result["weight"].tolist() == [0.125] * 8 + [0.25] * 4


def test_date_timeframe_weights_each_day_on_its_own(factors):
    result = FactorPortfolio(TimeFrame.DATE, WeightingType.EQUAL, AllocationType.INDEXING).calculate(factors)

    assert np.allclose(result.groupby("date")["weight"].sum(), 1.0)


def test_picking_weights_each_group_on_its_own(factors):
    result = FactorPortfolio(TimeFrame.DATE, WeightingType.EQUAL, AllocationType.PICKING).calculate(factors)

    assert result["weight"].tolist() == [0.5] * 12


@pytest.mark.parametrize("timeframe", list(TimeFrame))
def test_weight_groups_have_no_repeats(timeframe):
    groups = FactorPortfolio(timeframe, WeightingType.EQUAL, AllocationType.PICKING)._weight_groups()

    assert len(groups) == len(set(groups))
    assert groups == [*DataProcessor.period_columns(timeframe), "group"]


def test_a_week_across_new_year_is_one_period():
    factors = pd.DataFrame({
        "date": pd.to_datetime(["2024-12-30", "2025-01-02"], utc=True),   # Monday and Thursday of ISO week 1
        "ticker": ["A", "B"],
        "factor": [1.0, 2.0],
    })

    result = FactorPortfolio(TimeFrame.WEEK, WeightingType.EQUAL, AllocationType.INDEXING).calculate(factors)

    assert result["weight"].tolist() == [0.5, 0.5]


def test_picking_without_a_group_column_fails(factors):
    portfolio = FactorPortfolio(TimeFrame.QUARTER, WeightingType.EQUAL, AllocationType.PICKING)

    with pytest.raises(KeyError):
        portfolio.calculate(factors.drop(columns=["group"]))


def test_rows_with_empty_values_are_dropped(factors):
    factors.loc[0, "ticker"] = None

    result = FactorPortfolio(TimeFrame.QUARTER, WeightingType.EQUAL, AllocationType.INDEXING).calculate(factors)

    assert len(result) == len(factors) - 1


@pytest.mark.xfail(strict=True, reason="PortfolioSchema's date coerces to a plain datetime and drops UTC")
def test_dates_stay_utc(factors):
    result = FactorPortfolio(TimeFrame.QUARTER, WeightingType.EQUAL, AllocationType.INDEXING).calculate(factors)

    assert str(result["date"].dt.tz) == "UTC"


def test_allocation_types():
    assert AllocationType.INDEXING.columns == ["date"]
    assert AllocationType.PICKING.columns == ["date", "group"]
