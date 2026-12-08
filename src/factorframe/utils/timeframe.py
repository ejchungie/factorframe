"""TimeFrame: the rebalance period. `column` is the column Backtest and FactorPortfolio group by: the
date itself for DATE, else a calendar column from DataProcessor.extract_calendar_horizons (week, month,
quarter, year). `periods_per_year` is how many of these periods make a year (DATE counts trading days)."""
from enum import Enum

class TimeFrame(Enum):
    """Each member: its column and periods per year. `.value` is the (column, periods) tuple;
    TimeFrame("month") also works and finds the member by column."""

    DATE = ("date", 252)
    WEEK = ("week", 52)
    MONTH = ("month", 12)
    QUARTER = ("quarter", 4)
    YEAR = ("year", 1)

    def __init__(self, column: str, periods_per_year: int):
        self.column = column
        self.periods_per_year = periods_per_year

    @classmethod
    def _missing_(cls, value):
        """Lets TimeFrame("month") find a member by its column name."""
        for member in cls:
            if member.column == value:
                return member
        return None