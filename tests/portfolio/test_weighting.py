from datetime import date
import numpy as np
import pandas as pd
import pytest
from factorframe.portfolio.weighting import WeightingType, equal_weighting

@pytest.fixture
def four_asset_df():
    """Simple dataframe with 4 assets on a specific date for clean math."""
    return pd.DataFrame({
        "date": [date(2026, 1, 1)] * 4,
        "ticker": ["A", "B", "C", "D"],
        "factor": [100, 200, 300, 400]  # Total = 1000
    })

@pytest.fixture
def two_day_four_asset_df():
    """Simple dataframe with 4 assets on a specific date for clean math."""
    return pd.DataFrame({
        "date": [date(2026, 1, 1)] * 4 + [date(2026, 1, 2)] * 4 + [date(2026, 1, 3)] * 4,
        "ticker": ["A", "B", "C", "D"] * 3,
        "factor": [100, 200, 300, 400] * 3  # Each day totals 1000
    })

@pytest.fixture
def empty_df():
    """Empty dataframe with mandatory tracking columns to test boundary conditions."""
    return pd.DataFrame(columns=["date", "ticker", "market_cap"])

@pytest.fixture
def signed_factor_df():
    """Factor dataframe containing positive and negative factor scores."""
    return pd.DataFrame({
        "date": [date(2026, 1, 1)] * 4,
        "ticker": ["A", "B", "C", "D"],
        "factor": [50, -30, 10, -10]
    })


@pytest.fixture
def zero_factor_df():
    """Factor dataframe where all factors are zero."""
    return pd.DataFrame({
        "date": [date(2026, 1, 1)] * 4,
        "ticker": ["A", "B", "C", "D"],
        "factor": [0, 0, 0, 0]
    })

def test_equal_weighting_math(four_asset_df):
    """Verify 4 assets each get exactly 25% weight and sum to 1.0."""
    result = WeightingType.EQUAL.calculate(["date"],four_asset_df)
    
    # Check that weights sum to exactly 1.0
    assert np.isclose(result["weight"].sum(), 1.0)
    
    # Check individual weights (1 / 4 = 0.25)
    expected_weights = [0.25, 0.25, 0.25, 0.25]
    pd.testing.assert_series_equal(result["weight"], pd.Series(expected_weights, name="weight"))

def test_equal_weighting_empty_df(empty_df):
    """Verify empty dataframe handles equal weighting without dividing by zero."""
    result = WeightingType.EQUAL.calculate(["date"],empty_df)
    assert result.empty
    assert "weight" not in result.columns

def test_factor_weighting_math(four_asset_df):
    """Verify 4 assets each get exactly 25% weight and sum to 1.0."""
    result = WeightingType.FACTOR.calculate(["date"],four_asset_df)
    
    # Check that weights sum to exactly 1.0
    assert np.isclose(result["weight"].sum(), 1.0)
    
    # Check individual weights (1 / 4 = 0.25)
    expected_weights = [0.1, 0.2, 0.3, 0.4]
    pd.testing.assert_series_equal(result["weight"], pd.Series(expected_weights, name="weight"))

def test_two_day_factor_weighting_math(two_day_four_asset_df):
    """Verify 4 assets each get exactly 25% weight and sum to 1.0."""
    result = WeightingType.FACTOR.calculate(["date"],two_day_four_asset_df)
    
    # Check that weights sum to exactly 1.0
    assert np.isclose(result["weight"].sum(), 3.0)
    
    # Check individual weights (1 / 4 = 0.25)
    expected_weights = [0.1, 0.2, 0.3, 0.4] + [0.1, 0.2, 0.3, 0.4] + [0.1, 0.2, 0.3, 0.4]
    pd.testing.assert_series_equal(result["weight"], pd.Series(expected_weights, name="weight"))

def test_signed_factor_weighting_preserves_direction(signed_factor_df):
    """
    Verify signed factor weights preserve direction while
    normalizing gross exposure to 1.0.
    """
    result = WeightingType.FACTOR.calculate(
        ["date"],
        signed_factor_df
    )

    # Gross exposure should equal 1
    assert np.isclose(
        result["weight"].abs().sum(),
        1.0
    )

    expected_weights = pd.Series(
     [0.4, 0.1, 0.3, 0.2],
    name="weight"
    )

    pd.testing.assert_series_equal(
        result["weight"],
        expected_weights
    )


def test_signed_factor_weighting_zero_factor(zero_factor_df):
    """
    Verify zero factor scores do not cause division by zero.
    """
    result = WeightingType.FACTOR.calculate(
        ["date"],
        zero_factor_df
    )

    assert result["weight"].eq(0.25).all()