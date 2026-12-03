# src/code_clipper_factors/types.py
from enum import Enum

class TimeFrame(Enum):

    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    QUARTER = "quarter"
    YEAR = "year"
