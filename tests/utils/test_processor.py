from datetime import date, datetime, timezone
from unittest.mock import patch

import pandas as pd
import pytest

from factorframe.utils.data_processor import DataProcessor


def test_to_utc_date_conversion():
    """Different timezone strings normalize to the same UTC date."""
    # 10 PM in New York (-04:00) on June 15 is 2 AM on June 16 in UTC.
    data = pd.DataFrame({"date": ["2026-06-15 22:00:00-04:00", "2026-06-16 02:00:00Z"], "price": [100.0, 105.0]})
    result = DataProcessor.to_utc_date(data, date_column="date")
    expected = datetime(2026, 6, 16, tzinfo=timezone.utc)
    assert (result["date"] == expected).all()


def test_extract_calendar_horizons():
    """A date splits into numeric year, quarter, month and week."""
    data = pd.DataFrame({"date": [datetime(2026, 2, 15, tzinfo=timezone.utc)]})  # a Sunday
    row = DataProcessor.extract_calendar_horizons(data, date_column="date").iloc[0]
    assert (row["year"], row["quarter"], row["month"], row["week"]) == (2026, 1, 2, 7)


# Today's date -> the last market date: weekends roll back to Friday, weekdays stay.
@pytest.mark.parametrize("today, expected", [
    (date(2026, 10, 3), date(2026, 10, 2)),  # Saturday
    (date(2026, 10, 4), date(2026, 10, 2)),  # Sunday
    (date(2026, 10, 5), date(2026, 10, 5)),  # Monday
], ids=["saturday", "sunday", "weekday"])
@patch("factorframe.utils.data_processor.datetime")
def test_last_market_date(mock_datetime, today, expected):
    mock_datetime.now.return_value.date.return_value = today
    assert DataProcessor.last_market_date() == expected


# Observations per year -> the merge granularity chosen (wiggle room 20%).
@pytest.mark.parametrize("dates, timeframe, keys", [
    (pd.bdate_range("2024-01-01", periods=252, tz="UTC"), "date", ["date", "ticker"]),
    (pd.date_range("2024-01-01", periods=52, freq="7D", tz="UTC"), "week", ["year", "week", "ticker"]),
    (pd.date_range("2024-01-01", periods=45, freq="7D", tz="UTC"), "week", ["year", "week", "ticker"]),  # within wiggle room
    (pd.date_range("2024-01-01", periods=12, freq="MS", tz="UTC"), "month", ["year", "month", "ticker"]),
    (pd.date_range("2024-01-01", periods=4, freq="QS", tz="UTC"), "quarter", ["year", "quarter", "ticker"]),
    (pd.date_range("2020-01-01", periods=5, freq="YS", tz="UTC"), "year", ["year", "ticker"]),
], ids=["daily", "weekly", "weekly_wiggle_room", "monthly", "quarterly", "yearly"])
def test_choose_merge_timeframe(dates, timeframe, keys):
    data = pd.DataFrame({"date": dates, "ticker": "AAPL", "value": range(len(dates))})
    assert DataProcessor.choose_merge_timeframe(data, data, wiggle_room=0.20) == (timeframe, keys)
