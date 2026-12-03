"""TimeFrame: the rebalance period. Its value is also the calendar column Backtest and FactorPortfolio
group by (week, month, quarter, year, from DataProcessor.extract_calendar_horizons); DAY has no such
column yet."""
from enum import Enum

class TimeFrame(Enum):

    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    QUARTER = "quarter"
    YEAR = "year"
