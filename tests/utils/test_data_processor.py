from datetime import date, datetime, timezone
from unittest.mock import patch

import pandas as pd
import pytest

from factorframe.utils.data_processor import DataProcessor
from factorframe.utils.timeframe import TimeFrame


def test_to_utc_date_normalizes_time_zones_to_utc_midnight():
    # 10 PM in New York (-04:00) on June 15 is 2 AM on June 16 in UTC.
    data = pd.DataFrame({"date": ["2026-06-15 22:00:00-04:00", "2026-06-16 02:00:00Z"]})

    result = DataProcessor.to_utc_date(data)

    assert (result["date"] == datetime(2026, 6, 16, tzinfo=timezone.utc)).all()
    assert data["date"].iloc[0] == "2026-06-15 22:00:00-04:00"   # input untouched


@pytest.mark.parametrize("method", [DataProcessor.to_utc_date, DataProcessor.extract_calendar_horizons])
def test_missing_date_column_is_rejected(method):
    with pytest.raises(ValueError, match="not found"):
        method(pd.DataFrame({"day": ["2026-01-01"]}))


def test_extract_calendar_horizons():
    data = pd.DataFrame({"date": [datetime(2026, 2, 15, tzinfo=timezone.utc)]})  # a Sunday

    row = DataProcessor.extract_calendar_horizons(data).iloc[0]

    assert (row["year"], row["quarter"], row["month"], row["week"], row["iso_year"]) == (2026, 1, 2, 7, 2026)


def test_week_near_new_year_carries_its_iso_year():
    data = pd.DataFrame({"date": [datetime(2024, 12, 30, tzinfo=timezone.utc), datetime(2025, 1, 2, tzinfo=timezone.utc)]})

    result = DataProcessor.extract_calendar_horizons(data)

    assert result["year"].tolist() == [2024, 2025]
    assert result[["iso_year", "week"]].values.tolist() == [[2025, 1], [2025, 1]]   # one week, one key


@pytest.mark.parametrize("timeframe, columns", [
    (TimeFrame.DATE, ["date"]),
    (TimeFrame.WEEK, ["iso_year", "week"]),
    (TimeFrame.MONTH, ["year", "month"]),
    (TimeFrame.QUARTER, ["year", "quarter"]),
    (TimeFrame.YEAR, ["year"]),
])
def test_period_columns(timeframe, columns):
    assert DataProcessor.period_columns(timeframe) == columns


@pytest.mark.parametrize("today, expected", [
    (date(2026, 10, 3), date(2026, 10, 2)),
    (date(2026, 10, 4), date(2026, 10, 2)),
    (date(2026, 10, 5), date(2026, 10, 5)),
], ids=["saturday", "sunday", "weekday"])
@patch("factorframe.utils.data_processor.datetime")
def test_last_market_date(mock_datetime, today, expected):
    mock_datetime.now.return_value.date.return_value = today

    assert DataProcessor.last_market_date() == expected


def test_safe_merge_keeps_left_columns_when_both_have_them():
    left = pd.DataFrame({"ticker": ["A", "B"], "price": [1.0, 2.0]})
    right = pd.DataFrame({"ticker": ["A", "B"], "price": [9.0, 9.0], "sector": ["x", "y"]})

    result = DataProcessor.safe_merge(left, right, on=["ticker"])

    assert result.to_dict("list") == {"ticker": ["A", "B"], "price": [1.0, 2.0], "sector": ["x", "y"]}


def test_safe_merge_left_keeps_unmatched_rows():
    left = pd.DataFrame({"ticker": ["A", "B"]})
    right = pd.DataFrame({"ticker": ["A"], "sector": ["x"]})

    result = DataProcessor.safe_merge(left, right, on=["ticker"])

    assert len(result) == 2
    assert result["sector"].isna().tolist() == [False, True]


@pytest.mark.parametrize("left, right", [
    (pd.DataFrame({"x": [1]}), pd.DataFrame({"ticker": ["A"]})),
    (pd.DataFrame({"ticker": ["A"]}), pd.DataFrame({"x": [1]})),
], ids=["left", "right"])
def test_safe_merge_rejects_missing_key(left, right):
    with pytest.raises(KeyError, match="Merge column 'ticker'"):
        DataProcessor.safe_merge(left, right, on=["ticker"])


def test_safe_merge_rejects_repeated_right_keys():
    left = pd.DataFrame({"ticker": ["A"]})
    right = pd.DataFrame({"ticker": ["A", "A"], "sector": ["x", "y"]})

    with pytest.raises(ValueError, match="repeated key"):
        DataProcessor.safe_merge(left, right, on=["ticker"])


@pytest.mark.parametrize("timeframe, keys", [
    (TimeFrame.DATE, ["date", "ticker"]),
    (TimeFrame.WEEK, ["iso_year", "week", "ticker"]),
    (TimeFrame.MONTH, ["year", "month", "ticker"]),
    (TimeFrame.QUARTER, ["year", "quarter", "ticker"]),
    (TimeFrame.YEAR, ["year", "ticker"]),
])
def test_merge_keys(timeframe, keys):
    assert DataProcessor.merge_keys(timeframe) == keys


@pytest.mark.parametrize("dates, timeframe", [
    (pd.bdate_range("2024-01-01", periods=252, tz="UTC"), TimeFrame.DATE),
    (pd.date_range("2024-01-01", periods=52, freq="7D", tz="UTC"), TimeFrame.WEEK),
    (pd.date_range("2024-01-01", periods=45, freq="7D", tz="UTC"), TimeFrame.WEEK),
    (pd.date_range("2024-01-01", periods=12, freq="MS", tz="UTC"), TimeFrame.MONTH),
    (pd.date_range("2024-01-01", periods=4, freq="QS", tz="UTC"), TimeFrame.QUARTER),
    (pd.date_range("2020-01-01", periods=5, freq="YS", tz="UTC"), TimeFrame.YEAR),
], ids=["daily", "weekly", "weekly_within_wiggle_room", "monthly", "quarterly", "yearly"])
def test_choose_merge_timeframe(dates, timeframe):
    data = pd.DataFrame({"date": dates, "ticker": "AAPL"})

    assert DataProcessor.choose_merge_timeframe(data, data) == (timeframe, DataProcessor.merge_keys(timeframe))


def test_choose_merge_timeframe_uses_the_sparser_frame():
    daily = pd.DataFrame({"date": pd.bdate_range("2024-01-01", periods=252, tz="UTC"), "ticker": "AAPL"})
    quarterly = pd.DataFrame({"date": pd.date_range("2024-01-01", periods=4, freq="QS", tz="UTC"), "ticker": "AAPL"})

    assert DataProcessor.choose_merge_timeframe(daily, quarterly)[0] is TimeFrame.QUARTER


def test_choose_merge_timeframe_counts_dates_not_rows():
    dates = pd.date_range("2024-01-01", periods=12, freq="MS", tz="UTC")
    data = pd.DataFrame({"date": dates.repeat(3), "ticker": ["A", "B", "C"] * 12})

    assert DataProcessor.choose_merge_timeframe(data, data)[0] is TimeFrame.MONTH
