import pytest

from factorframe.utils.timeframe import TimeFrame


@pytest.mark.parametrize("member, column, periods", [
    (TimeFrame.DATE, "date", 252),
    (TimeFrame.WEEK, "week", 52),
    (TimeFrame.MONTH, "month", 12),
    (TimeFrame.QUARTER, "quarter", 4),
    (TimeFrame.YEAR, "year", 1),
])
def test_members(member, column, periods):
    assert (member.column, member.periods_per_year) == (column, periods)
    assert member.value == (column, periods)


@pytest.mark.parametrize("member", list(TimeFrame))
def test_found_by_column(member):
    assert TimeFrame(member.column) is member


@pytest.mark.parametrize("member", list(TimeFrame))
def test_found_by_value(member):
    assert TimeFrame(member.value) is member


@pytest.mark.parametrize("value", ["day", "hour", 12])
def test_unknown_value_is_rejected(value):
    with pytest.raises(ValueError):
        TimeFrame(value)
