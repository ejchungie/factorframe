import pandas as pd
import pytest

from factorframe.factor.composite.corr_composite import CorrCompositeFactor
from factorframe.factor.composite.mean_composite import MeanCompositeFactor
from factorframe.factor.composite.regression_composite import RegressionCompositeFactor
from factorframe.utils.timeframe import TimeFrame

COMPOSITES = [MeanCompositeFactor, CorrCompositeFactor, RegressionCompositeFactor]


@pytest.mark.parametrize("composite", COMPOSITES)
def test_settings_are_stored(composite):
    factor = composite(TimeFrame.QUARTER, delay=2, memory=5)

    assert (factor.timeframe, factor.factor_delay, factor.factor_memory) == (TimeFrame.QUARTER, 2, 5)


@pytest.mark.parametrize("composite", COMPOSITES)
@pytest.mark.parametrize("delay, memory", [(-1, 1), (0, 0)], ids=["negative_delay", "zero_memory"])
def test_bad_settings_are_rejected(composite, delay, memory):
    with pytest.raises(ValueError):
        composite(TimeFrame.QUARTER, delay=delay, memory=memory)


@pytest.mark.parametrize("composite", COMPOSITES)
def test_input_is_not_changed(composite, two_ticker_composite_data):
    original = two_ticker_composite_data.copy(deep=True)

    composite(TimeFrame.QUARTER, delay=1, memory=20).calculate(two_ticker_composite_data)

    pd.testing.assert_frame_equal(two_ticker_composite_data, original)


def test_mean_averages_factor_columns_and_ignores_return(two_ticker_composite_data):
    result = MeanCompositeFactor(TimeFrame.QUARTER, delay=1, memory=1).calculate(two_ticker_composite_data)

    assert list(result.columns) == ["date", "ticker", "factor"]
    assert len(result) == len(two_ticker_composite_data)
    assert result.groupby("ticker")["factor"].first().to_dict() == {"AAPL": 15.0, "MSFT": 30.0}


def test_mean_rejects_missing_identity_columns():
    with pytest.raises(ValueError, match="missing required columns"):
        MeanCompositeFactor(TimeFrame.QUARTER, delay=1, memory=1).calculate(pd.DataFrame({"feature": [1.0]}))


@pytest.mark.parametrize("composite", [MeanCompositeFactor, CorrCompositeFactor])
def test_rejects_data_with_no_factor_columns(composite, two_ticker_composite_data):
    data = two_ticker_composite_data[["date", "ticker", "return"]]

    with pytest.raises(ValueError, match="at least one factor column"):
        composite(TimeFrame.QUARTER, delay=1, memory=1).calculate(data)


def test_corr_scores_every_date_after_the_first_memory_dates(two_ticker_composite_data):
    result = CorrCompositeFactor(TimeFrame.QUARTER, delay=1, memory=20).calculate(two_ticker_composite_data)

    assert list(result.columns) == ["date", "ticker", "factor"]
    assert result["date"].nunique() == 40 - 20
    assert result["date"].min() == two_ticker_composite_data["date"].unique()[20]


def test_corr_requires_return():
    data = pd.DataFrame({"date": [pd.Timestamp("2026-01-01")], "ticker": ["A"], "f": [1.0]})

    with pytest.raises(ValueError, match="missing required columns"):
        CorrCompositeFactor(TimeFrame.QUARTER, delay=1, memory=1).calculate(data)


@pytest.mark.parametrize("x, y, expected", [
    ([1.0, 2.0, 3.0], [2.0, 4.0, 6.0], 1.0),
    ([1.0, 2.0, 3.0], [6.0, 4.0, 2.0], -1.0),
    ([1.0, 1.0, 1.0], [1.0, 2.0, 3.0], 0.0),
    ([1.0, 2.0], [1.0, 2.0], 0.0),
], ids=["perfect", "inverse", "no_variance", "too_few_rows"])
def test_safe_corr(x, y, expected):
    factor = CorrCompositeFactor(TimeFrame.QUARTER, delay=1, memory=1)

    assert factor.safe_corr(pd.Series(x), pd.Series(y), min_periods=3) == pytest.approx(expected)


def test_corr_with_too_few_dates_returns_empty_frame(two_ticker_composite_data):
    result = CorrCompositeFactor(TimeFrame.QUARTER, delay=1, memory=50).calculate(two_ticker_composite_data)

    assert result.empty
    assert list(result.columns) == ["date", "ticker", "factor"]


def test_regression_scores_every_date_after_memory(two_ticker_composite_data):
    result = RegressionCompositeFactor(TimeFrame.QUARTER, delay=4, memory=20).calculate(two_ticker_composite_data)

    assert list(result.columns) == ["date", "ticker", "factor"]
    assert result["date"].nunique() == 20   # dates 20-39, in yearly blocks of 4
    assert result["date"].max() == two_ticker_composite_data["date"].max()


def test_regression_scores_a_short_last_block(two_ticker_composite_data):
    data = two_ticker_composite_data.iloc[:-4]   # 38 dates: the last block has 2

    result = RegressionCompositeFactor(TimeFrame.QUARTER, delay=1, memory=20).calculate(data)

    assert result["date"].nunique() == 18


def test_regression_recovers_a_linear_relation():
    dates = pd.date_range("2026-01-01", periods=12, tz="UTC")
    data = pd.DataFrame({
        "date": dates.repeat(3),
        "ticker": ["A", "B", "C"] * 12,
        "feature_1": [1.0, 2.0, 3.0, 2.0, 4.0, 1.0] * 6,
    })
    data["return"] = 0.01 * data["feature_1"]

    result = RegressionCompositeFactor(TimeFrame.DATE, delay=0, memory=4).calculate(data)
    expected = 0.01 * data.set_index(["date", "ticker"]).loc[
        list(zip(result["date"], result["ticker"])), "feature_1"].to_numpy()

    assert result["factor"].to_numpy() == pytest.approx(expected)


def test_regression_skips_windows_with_too_few_rows():
    data = pd.DataFrame({
        "date": pd.date_range("2026-01-01", periods=7),
        "ticker": ["AAPL"] * 7,
        "feature_1": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0],
        "return": [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07],
    })

    result = RegressionCompositeFactor(TimeFrame.QUARTER, delay=1, memory=2, min_periods_buffer=10).calculate(data)

    assert result.empty
