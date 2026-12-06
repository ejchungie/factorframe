import pytest
import pandas as pd
import numpy as np
from datetime import date
from factorframe.metric.metric import MetricType, Metrics

@pytest.fixture
def static_portfolio_data():
    """
    Generates a 3-day history for two assets with predictable returns.
    Asset A moves: $100 -> $110 (10%) -> $121 (10%)
    Asset B moves: $100 -> $90 (-10%) -> $81 (-10%)
    Weighted 50/50, the daily portfolio return will be exactly 0.0% everyday.
    """
    return pd.DataFrame({
        "date": [
            date(2026, 1, 1), date(2026, 1, 1),
            date(2026, 1, 2), date(2026, 1, 2),
            date(2026, 1, 3), date(2026, 1, 3),
        ],
        "ticker": ["A", "B", "A", "B", "A", "B"],
        "price": [100.0, 100.0, 110.0, 90.0, 121.0, 81.0],
        "weight": [0.5, 0.5, 0.5, 0.5, 0.5, 0.5]
    })


def test_performance_metrics_math(static_portfolio_data):
    """
    Verifies metric engine math on flat portfolio results.
    A net-zero portfolio should yield 0 total return, 0 volatility, and 0 drawdown.
    """
    total_return = Metrics(MetricType.TOTAL_RETURN).calculate(static_portfolio_data)
    volatility = Metrics(MetricType.ANNUALIZED_VOLATILITY).calculate(static_portfolio_data)
    sharpe = Metrics(MetricType.SHARPE_RATIO).calculate(static_portfolio_data)
    max_drawdown = Metrics(MetricType.MAX_DRAWDOWN).calculate(static_portfolio_data)

    assert np.isclose(total_return, 0.0)
    assert np.isclose(volatility, 0.0)
    assert np.isclose(sharpe, 0.0)
    assert np.isclose(max_drawdown, 0.0)


def test_metric_type_selects_strategy(static_portfolio_data):
    """The enum-backed strategy API supports named metric selection."""
    results = [
        metric_type.create().calculate(static_portfolio_data)
        for metric_type in MetricType
    ]

    assert len(results) == 10
    assert all(isinstance(result, (float, pd.Series)) for result in results)


def test_ticker_metrics_are_single_metric_series(static_portfolio_data):
    """Ticker strategies return one named metric for each ticker."""
    total_returns = Metrics(MetricType.TICKER_TOTAL_RETURN).calculate(
        static_portfolio_data
    )
    volatility = Metrics(MetricType.TICKER_ANNUALIZED_VOLATILITY).calculate(
        static_portfolio_data
    )
    max_drawdown = Metrics(MetricType.TICKER_MAX_DRAWDOWN).calculate(
        static_portfolio_data
    )
    average_weight = Metrics(MetricType.TICKER_AVERAGE_WEIGHT).calculate(
        static_portfolio_data
    )

    assert np.isclose(total_returns["A"], 0.21)
    assert np.isclose(total_returns["B"], -0.19)
    assert np.isclose(volatility["A"], 0.0)
    assert np.isclose(volatility["B"], 0.0)
    assert np.isclose(max_drawdown["A"], 0.0)
    assert np.isclose(max_drawdown["B"], -0.19)
    assert np.isclose(average_weight["A"], 0.5)
    assert np.isclose(average_weight["B"], 0.5)


def test_drawdown_calculation():
    """Forces an explicit drawdown event to check peak-to-trough math."""
    # Portfolio peaks at $100, drops to $80 (-20% drawdown), recovers to $90
    data = pd.DataFrame({
        "date": [date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3)],
        "ticker": ["A", "A", "A"],
        "price": [100.0, 80.0, 90.0],
        "weight": [1.0, 1.0, 1.0]
    })
    
    metrics = Metrics(MetricType.MAX_DRAWDOWN).calculate(data)
    
    # Max drawdown from 100 to 80 is exactly -20%
    assert np.isclose(metrics, -0.20)
