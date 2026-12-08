from datetime import date

import numpy as np
import pandas as pd
import pytest

from factorframe.metric.metric import MetricType, Metrics


@pytest.fixture
def flat_portfolio():
    """A rises 10% a day, B falls 10% a day; held 50/50 the portfolio return is 0 every day."""
    return pd.DataFrame({
        "date": [date(2026, 1, d) for d in (1, 1, 2, 2, 3, 3)],
        "ticker": ["A", "B"] * 3,
        "price": [100.0, 100.0, 110.0, 90.0, 121.0, 81.0],
        "weight": [0.5] * 6,
    })


@pytest.fixture
def rise_then_fall():
    """One stock fully held: 100 -> 120 -> 90 -> 99."""
    return pd.DataFrame({
        "date": [date(2026, 1, d) for d in (1, 2, 3, 4)],
        "ticker": ["A"] * 4,
        "price": [100.0, 120.0, 90.0, 99.0],
        "weight": [1.0] * 4,
    })


@pytest.mark.parametrize("metric", [
    MetricType.TOTAL_RETURN, MetricType.ANNUALIZED_VOLATILITY, MetricType.SHARPE_RATIO, MetricType.MAX_DRAWDOWN,
])
def test_flat_portfolio_scores_zero(metric, flat_portfolio):
    assert Metrics(metric).calculate(flat_portfolio) == pytest.approx(0.0)


def test_a_weight_earns_from_the_next_move_only():
    """B is bought on day 2 (weight 0 -> 1) and A sold; day 2's moves were earned on day 1's weights."""
    data = pd.DataFrame({
        "date": [date(2026, 1, d) for d in (1, 1, 2, 2, 3, 3)],
        "ticker": ["A", "B"] * 3,
        "price": [100.0, 100.0, 110.0, 150.0, 110.0, 165.0],
        "weight": [1.0, 0.0, 0.0, 1.0, 0.0, 1.0],
    })

    # day 2: A's +10% on weight 1; day 3: B's +10% on weight 1. B's +50% on day 2 was not held.
    assert Metrics(MetricType.TOTAL_RETURN).calculate(data) == pytest.approx(1.1 * 1.1 - 1)


def test_total_return(rise_then_fall):
    assert Metrics(MetricType.TOTAL_RETURN).calculate(rise_then_fall) == pytest.approx(-0.01)


def test_max_drawdown(rise_then_fall):
    assert Metrics(MetricType.MAX_DRAWDOWN).calculate(rise_then_fall) == pytest.approx(-0.25)


def test_volatility_is_annualized(rise_then_fall):
    returns = pd.Series([0.2, -0.25, 0.1])

    assert Metrics(MetricType.ANNUALIZED_VOLATILITY, periods_per_year=4).calculate(rise_then_fall) == \
        pytest.approx(returns.std() * 2)


def test_sharpe_subtracts_the_risk_free_rate(rise_then_fall):
    returns = pd.Series([0.2, -0.25, 0.1])
    expected = (returns - 0.04 / 4).mean() / returns.std() * 2

    assert Metrics(MetricType.SHARPE_RATIO, risk_free_rate=0.04, periods_per_year=4).calculate(rise_then_fall) == \
        pytest.approx(expected)


def test_ticker_metrics_return_one_value_per_ticker(flat_portfolio):
    total = Metrics(MetricType.TICKER_TOTAL_RETURN).calculate(flat_portfolio)
    drawdown = Metrics(MetricType.TICKER_MAX_DRAWDOWN).calculate(flat_portfolio)
    weight = Metrics(MetricType.TICKER_AVERAGE_WEIGHT).calculate(flat_portfolio)
    average = Metrics(MetricType.TICKER_AVERAGE_RETURN).calculate(flat_portfolio)

    assert total.to_dict() == pytest.approx({"A": 0.21, "B": -0.19})
    assert drawdown.to_dict() == pytest.approx({"A": 0.0, "B": -0.19})
    assert weight.to_dict() == {"A": 0.5, "B": 0.5}
    assert average.to_dict() == pytest.approx({"A": 0.1, "B": -0.1})


def test_ticker_volatility_and_sharpe_are_zero_for_steady_returns(flat_portfolio):
    volatility = Metrics(MetricType.TICKER_ANNUALIZED_VOLATILITY).calculate(flat_portfolio)
    sharpe = Metrics(MetricType.TICKER_SHARPE_RATIO).calculate(flat_portfolio)

    assert np.allclose(volatility.to_numpy(), 0.0)
    assert np.allclose(sharpe.to_numpy(), 0.0)


def test_every_metric_type_runs(flat_portfolio):
    assert len([metric.create().calculate(flat_portfolio) for metric in MetricType]) == len(MetricType)


def test_metric_type_can_be_named_by_value(flat_portfolio):
    assert Metrics("total_return").metric_type is MetricType.TOTAL_RETURN


def test_unknown_metric_is_rejected():
    with pytest.raises(ValueError):
        Metrics("alpha")


def test_input_must_have_positive_prices(flat_portfolio):
    with pytest.raises(Exception):
        Metrics(MetricType.TOTAL_RETURN).calculate(flat_portfolio.assign(price=0.0))
