import numpy as np
import pandas as pd
import pytest

from factorframe.portfolio.weighting import WeightingType


@pytest.fixture
def two_days():
    return pd.DataFrame({
        "date": ["2026-01-01"] * 4 + ["2026-01-02"] * 2,
        "ticker": ["A", "B", "C", "D", "A", "B"],
        "factor": [100.0, 200.0, 300.0, 400.0, -5.0, 5.0],
    })


def test_members():
    assert [member.key for member in WeightingType] == ["equal", "factor"]


def test_equal_gives_one_over_n_per_group(two_days):
    result = WeightingType.EQUAL.calculate(["date"], two_days)

    assert result["weight"].tolist() == [0.25] * 4 + [0.5] * 2


def test_factor_weights_by_percentile_rank(two_days):
    result = WeightingType.FACTOR.calculate(["date"], two_days)

    # ranks 0.25, 0.5, 0.75, 1.0 sum to 2.5
    assert result["weight"].iloc[:4].tolist() == pytest.approx([0.1, 0.2, 0.3, 0.4])
    assert "factor_rank" not in result


@pytest.mark.parametrize("weighting", list(WeightingType))
def test_weights_sum_to_one_per_group(weighting, two_days):
    result = weighting.calculate(["date"], two_days)

    assert np.allclose(result.groupby("date")["weight"].sum(), 1.0)


@pytest.mark.parametrize("weighting", list(WeightingType))
def test_factor_weights_are_long_only(weighting, two_days):
    assert (weighting.calculate(["date"], two_days)["weight"] >= 0).all()


@pytest.mark.parametrize("weighting", list(WeightingType))
def test_empty_input_is_returned_unchanged(weighting):
    empty = pd.DataFrame(columns=["date", "ticker", "factor"])

    assert weighting.calculate(["date"], empty).empty


@pytest.mark.parametrize("weighting", list(WeightingType))
def test_input_is_not_changed(weighting, two_days):
    original = two_days.copy(deep=True)

    weighting.calculate(["date"], two_days)

    pd.testing.assert_frame_equal(two_days, original)
