# utils

## TimeFrame (`timeframe.py`)

The rebalance period. Each member has a `column` (what data is grouped or joined by) and `periods_per_year`.

| Member | column | periods_per_year |
|---|---|---|
| `DATE` | `date` | 252 (trading days) |
| `WEEK` | `week` | 52 |
| `MONTH` | `month` | 12 |
| `QUARTER` | `quarter` | 4 |
| `YEAR` | `year` | 1 |

```python
TimeFrame.MONTH.column             # "month"
TimeFrame.MONTH.periods_per_year   # 12
TimeFrame("month")                 # TimeFrame.MONTH, found by column
```

`.value` is the `(column, periods_per_year)` tuple; use `.column` for the column name.

## DataProcessor (`data_processor.py`)

Static helpers for dates and merges.

| Method | What it does |
|---|---|
| `last_market_date()` | today's UTC date, moved back to Friday on weekends (holidays are not handled) |
| `to_utc_date(df, date_column)` | a copy with the date column as UTC midnight timestamps |
| `extract_calendar_horizons(df, date_column)` | a copy with integer `iso_year`, `week` (ISO), `month`, `quarter` and `year` columns |
| `safe_merge(left, right, on, how)` | joins on `on`; columns both frames share (besides `on`) are kept from `left`; raises `ValueError` if `right` repeats a key, so rows never multiply |
| `period_columns(timeframe)` | the columns naming one period: `[date]`, `[iso_year, week]`, `[year, month]`, `[year, quarter]` or `[year]` |
| `merge_keys(timeframe)` | `period_columns(timeframe)` plus `ticker` |
| `choose_merge_timeframe(left, right, date_column, wiggle_room)` | picks the `TimeFrame` whose `periods_per_year` matches the sparser frame's distinct dates per year (within `wiggle_room`), and its merge keys |

Weeks are keyed by ISO year, not calendar year: 30 Dec 2024 and 2 Jan 2025 are both ISO week 1 of 2025, so
they land in one period.

```python
from factorframe.utils.data_processor import DataProcessor

timeframe, keys = DataProcessor.choose_merge_timeframe(financials, prices)
merged = DataProcessor.safe_merge(prices, financials, on=keys)
```
