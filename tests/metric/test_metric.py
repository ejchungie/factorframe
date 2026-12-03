import pytest
import pandas as pd
import numpy as np
from datetime import date
from factorframe.metric.metric import Metrics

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
    engine = Metrics(risk_free_rate=0.0)
    metrics = engine.calculate(static_portfolio_data)

    assert isinstance(metrics, dict)
    assert np.isclose(metrics["total_return"], 0.0)
    assert np.isclose(metrics["annualized_volatility"], 0.0)
    assert np.isclose(metrics["max_drawdown"], 0.0)


def test_drawdown_calculation():
    """Forces an explicit drawdown event to check peak-to-trough math."""
    # Portfolio peaks at $100, drops to $80 (-20% drawdown), recovers to $90
    data = pd.DataFrame({
        "date": [date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3)],
        "ticker": ["A", "A", "A"],
        "price": [100.0, 80.0, 90.0],
        "weight": [1.0, 1.0, 1.0]
    })
    
    engine = Metrics()
    metrics = engine.calculate(data)
    
    # Max drawdown from 100 to 80 is exactly -20%
    assert np.isclose(metrics["max_drawdown"], -0.20)


def test_portfolio_time_series_structure(static_portfolio_data):
    """
    Verifies that the portfolio method compresses dates and handles the timeline index safely.
    It drops the first date because day one cannot establish a return baseline.
    """
    engine = Metrics()
    portfolio_df = engine.portfolio(static_portfolio_data)

    # 3 unique dates total minus day 1 leaves exactly 2 chronological output steps
    assert isinstance(portfolio_df, pd.DataFrame)
    assert len(portfolio_df) == 2
    assert "date" in portfolio_df.columns
    assert "weighted_return" in portfolio_df.columns
    assert "equity_curve" in portfolio_df.columns
    
    # Net-zero returns means equity curve change remains exactly zero
    assert np.allclose(portfolio_df["weighted_return"], 0.0)
    assert np.allclose(portfolio_df["equity_curve"], 0.0)


def test_ticker_analysis_metrics(static_portfolio_data):
    """
    Verifies individual asset analytics generated inside ticker_analysis loops.
    Ensures that asset A and asset B tracking lines parse independent trajectories.
    """
    engine = Metrics(periods_per_year=252)
    analysis_df = engine.ticker_analysis(static_portfolio_data)

    assert isinstance(analysis_df, pd.DataFrame)
    
    # Verify Total Return Math: (121/100)-1 = 21% and (81/100)-1 = -19%
    assert np.isclose(analysis_df.loc[analysis_df["ticker"] == "A", "total_return"], 0.21)
    assert np.isclose(analysis_df.loc[analysis_df["ticker"] == "B", "total_return"], -0.19)
    
    # Verify Average Weight
    assert np.isclose(analysis_df.loc[analysis_df["ticker"] == "A", "average_weight"], 0.5)
    assert np.isclose(analysis_df.loc[analysis_df["ticker"] == "B", "average_weight"], 0.5)

    # Verify Drawdown: Asset A is up-only (0 drawdown), Asset B drops directly from 100 to 81 (-19% drawdown)
    assert np.isclose(analysis_df.loc[analysis_df["ticker"] == "A", "max_drawdown"], 0.0)
    assert np.isclose(analysis_df.loc[analysis_df["ticker"] == "B", "max_drawdown"], -0.19)


def test_ticker_analysis_volatility_scaling():
    """
    Verifies that asset return volatility correctly accounts for sample variances 
    and rescales by root-T using class definitions.
    """
    # Daily returns: Day 2 = +10%, Day 3 = -10%
    data = pd.DataFrame({
        "date": [date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3)],
        "ticker": ["A", "A", "A"],
        "price": [100.0, 110.0, 99.0],
        "weight": [1.0, 1.0, 1.0]
    })
    
    periods = 252
    engine = Metrics(periods_per_year=periods)
    analysis_df = engine.ticker_analysis(data)
    
    returns_arr = np.array([0.10, -0.10])
    expected_daily_vol = np.std(returns_arr, ddof=1)
    expected_annual_vol = expected_daily_vol * np.sqrt(periods)
    
    assert np.isclose(analysis_df.loc[analysis_df["ticker"] == "A", "volatility"], expected_annual_vol)
