import numpy as np
import pytest
import pandas as pd
from pandas import DataFrame

from factorframe.factor.composite.regression_composite import RegressionCompositeFactor
from factorframe.utils.timeframe import TimeFrame

@pytest.fixture
def sample_market_data():
    """Two tickers over 40 quarters with constant features and returns."""
    dates = pd.date_range(start="1900-01-01", periods=40, freq="QS")
    return pd.DataFrame({
        "date": dates.repeat(2),
        "ticker": ["AAPL", "MSFT"] * 40,
        "feature_1": [10.0, 20.0] * 40,
        "feature_2": [20.0, 40.0] * 40,
        "return": [0.001, 0.001] * 40,
    })


@pytest.fixture
def exactly_determined_data():
    """
    Single feature, 2 tickers, 1 date: exactly 2 observations for an
    intercept + 1 slope model, and return is a perfect linear function
    of the feature. The regression should recover it exactly, so
    predictions on the fitting window equal actual returns exactly.
    """
    data = {
        "date": pd.date_range(start="2026-01-01", periods=1).repeat(2),
        "ticker": ["AAPL", "MSFT"],
        "feature_1": [1.0, 3.0],
        "return": [0.01, 0.03],  # return = 0.01 * feature_1
    }
    return pd.DataFrame(data)


@pytest.fixture
def varying_return_data():
    """
    Two tickers, three dates, feature_1 correlated with return but with
    some noise, so the model is non-degenerate across the whole window.
    """
    data = {
        "date": pd.date_range(start="2026-01-01", periods=3).repeat(2),
        "ticker": ["AAPL", "MSFT"] * 3,
        "feature_1": [1.0, 2.0, 1.5, 2.5, 2.0, 3.0],
        "return": [0.01, 0.02, 0.012, 0.021, 0.02, 0.03],
    }
    return pd.DataFrame(data)


def test_composite_factor_properties():
    """Settings are stored and returned (the factor no longer takes a name)."""
    factor = RegressionCompositeFactor(timeframe=TimeFrame.QUARTER, delay=2, memory=5)
    assert (factor.timeframe, factor.factor_delay, factor.factor_memory) == (TimeFrame.QUARTER, 2, 5)


def test_regression_composite_factor_calculation_structure(sample_market_data):
    """Output columns, row count and dates: the first memory + delay quarters have no score."""
    factor = RegressionCompositeFactor(timeframe=TimeFrame.QUARTER, delay=4, memory=20)
    result = factor.calculate(sample_market_data.copy())

    assert isinstance(result, DataFrame)
    assert list(result.columns) == ["date", "ticker", "factor"]
    assert result.index.size == 32  # (40 - 20 - 4) quarters x 2 tickers
    assert result["date"].nunique() == sample_market_data["date"].nunique() - factor.factor_memory - 4


def test_regression_rejects_insufficient_observations():
    data = pd.DataFrame({
        "date": pd.date_range("2026-01-01", periods=7),
        "ticker": ["AAPL"] * 7,
        "feature_1": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0],
        "return": [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07],
    })
    factor = RegressionCompositeFactor(
        timeframe=TimeFrame.QUARTER,
        delay=1,
        memory=2,
        min_periods_buffer=10,
    )

    with pytest.raises(ValueError, match="not enough observations"):
        factor.calculate(data)


# def test_zero_variance_return_yields_zero_factor(sample_market_data):
#     """
#     When return has no variance in the window (constant return), the
#     fit should be skipped entirely and every row should score 0.0 -
#     mirrors safe_corr's zero-variance guard in the corr composite.
#     """
#     factor = RegressionCompositeFactor(
#         name="test_reg", timeframe=TimeFrame.QUARTER, delay=1, memory=1
#     )

#     result = factor.calculate(sample_market_data.copy())

#     assert (result["factor"] == 0.0).all()


# def test_exact_fit_recovers_actual_return(exactly_determined_data):
#     """
#     With exactly as many observations as parameters (2 obs, intercept +
#     1 slope), the regression should fit the two points exactly, so
#     predicting on the same window reproduces the actual return values.
#     """
#     factor = RegressionCompositeFactor(
#         name="test_reg",
#         timeframe=TimeFrame.QUARTER,
#         delay=1,
#         memory=1,
#         min_periods_buffer=10,
#     )

#     result = factor.calculate(exactly_determined_data.copy())

#     expected = exactly_determined_data["return"].tolist()
#     assert result["factor"].tolist() == pytest.approx(expected, abs=1e-9)


# def test_standardize_does_not_change_exact_fit(exactly_determined_data):
#     """
#     Standardization is just an affine rescaling of the input; with an
#     intercept in the model, it shouldn't change predictions in an
#     exactly-determined single-feature fit.
#     """
#     factor_scaled = RegressionCompositeFactor(
#         name="test_reg", timeframe=TimeFrame.QUARTER, delay=1, memory=1,
#         standardize=True,
#     )
#     factor_unscaled = RegressionCompositeFactor(
#         name="test_reg", timeframe=TimeFrame.QUARTER, delay=1, memory=1,
#         standardize=False,
#     )

#     result_scaled = factor_scaled.calculate(exactly_determined_data.copy())
#     result_unscaled = factor_unscaled.calculate(exactly_determined_data.copy())

#     assert result_scaled["factor"].tolist() == pytest.approx(
#         result_unscaled["factor"].tolist(), abs=1e-9
#     )


# def test_insufficient_observations_yields_zero_factor():
#     """
#     A single-ticker window (1 observation) can't support a fit that
#     needs at least n_features + 1 points, so the model should be
#     skipped and the row should score 0.0.
#     """
#     data = pd.DataFrame({
#         "date": pd.date_range(start="2026-01-01", periods=3),
#         "ticker": ["AAPL"] * 3,
#         "feature_1": [1.0, 2.0, 3.0],
#         "return": [0.01, 0.02, 0.03],
#     })

#     factor = RegressionCompositeFactor(
#         name="test_reg", timeframe=TimeFrame.QUARTER, delay=1, memory=1
#     )

#     result = factor.calculate(data)

#     assert (result["factor"] == 0.0).all()


# def test_nan_feature_on_current_date_scores_zero_for_that_row(varying_return_data):
#     """
#     If a row's features contain NaN on the date being scored, that row
#     should get 0.0 while other rows on the same date with valid
#     features still get a real prediction.
#     """
#     data = varying_return_data.copy()
#     last_date = data["date"].max()
#     nan_mask = (data["date"] == last_date) & (data["ticker"] == "AAPL")
#     data.loc[nan_mask, "feature_1"] = np.nan

#     factor = RegressionCompositeFactor(
#         name="test_reg", timeframe=TimeFrame.QUARTER, delay=1, memory=3
#     )

#     result = factor.calculate(data)

#     last_date_rows = result[result["date"] == last_date]
#     aapl_score = last_date_rows.loc[last_date_rows["ticker"] == "AAPL", "factor"].iloc[0]
#     msft_score = last_date_rows.loc[last_date_rows["ticker"] == "MSFT", "factor"].iloc[0]

#     assert aapl_score == 0.0
#     assert msft_score != 0.0


# def test_fit_intercept_false_matches_hand_computed_slope(exactly_determined_data):
#     """
#     With fit_intercept=False and standardize=False, the least-squares
#     slope through the origin is sum(x*y)/sum(x*x). For feature_1=[1,3]
#     and return=[0.01,0.03] this happens to equal 0.01, matching the
#     intercept-fit case, so we can pin down the exact expected output by
#     hand and confirm fit_intercept is actually being respected.
#     """
#     factor_no_intercept = RegressionCompositeFactor(
#         name="test_reg", timeframe=TimeFrame.QUARTER, delay=1, memory=1,
#         fit_intercept=False, standardize=False,
#     )

#     result = factor_no_intercept.calculate(exactly_determined_data.copy())

#     expected = [0.01 * 1.0, 0.01 * 3.0]
#     assert result["factor"].tolist() == pytest.approx(expected, abs=1e-9)


# def test_calculation_with_missing_columns():
#     """Verify calculation behavior if 'ticker' or 'date' are missing."""
#     factor = RegressionCompositeFactor(
#         name="test_reg", timeframe=TimeFrame.QUARTER, delay=1, memory=1
#     )

#     incomplete_data = pd.DataFrame({
#         "date": pd.date_range(start="2026-01-01", periods=2),
#         "f1": [10.0, 20.0],
#         "f2": [30.0, 40.0],
#     })

#     with pytest.raises(KeyError):
#         factor.calculate(incomplete_data)
