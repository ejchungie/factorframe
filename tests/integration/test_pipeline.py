"""The README quickstart, end to end: a factor, its portfolio weights and a metric."""
import numpy as np
import pytest
from pandas import DataFrame

from factorframe.definitions.financials import generate_financial_dummy_data
from factorframe.factor.single_factor import SingleFactor
from factorframe.metric.metric import MetricType, Metrics
from factorframe.portfolio.allocations import AllocationType
from factorframe.portfolio.factor_portfolio import FactorPortfolio
from factorframe.portfolio.weighting import WeightingType
from factorframe.utils.timeframe import TimeFrame


class EquityToAssets(SingleFactor):
    name = "equity_to_assets"
    timeframe = TimeFrame.QUARTER
    factor_delay = 1
    factor_memory = 1

    def factor_calculations(self, data: DataFrame) -> DataFrame:
        data["factor"] = data["total_equity"] / data["total_assets"]
        return data.dropna(subset=["date"])[["date", "ticker", "factor"]]


@pytest.mark.parametrize("weighting", list(WeightingType))
def test_quickstart(weighting):
    financials = generate_financial_dummy_data(num_tickers=10, num_years=5)
    factors = EquityToAssets().calculate(financials)

    weights = FactorPortfolio(TimeFrame.QUARTER, weighting, AllocationType.INDEXING).calculate(factors)
    weights["date"] = weights["date"].dt.tz_localize("UTC")   # FactorPortfolio drops UTC (see test_dates_stay_utc)
    held = weights.merge(financials[["date", "ticker", "price"]], on=["date", "ticker"])
    total = Metrics(MetricType.TOTAL_RETURN, periods_per_year=TimeFrame.QUARTER.periods_per_year).calculate(held)

    assert len(held) == len(factors)
    assert np.allclose(held.groupby("date")["weight"].sum(), 1.0)
    assert np.isfinite(total)
