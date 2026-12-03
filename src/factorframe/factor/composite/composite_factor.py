"""CompositeFactor: base class for a factor that combines several factor columns into one.

Input: date, ticker, one column per sub-factor and, for the correlation and regression
composites, a `return` column. Output: date, ticker, factor."""
from abc import ABC
from factorframe.factor.base_factor import BaseFactor
from factorframe.utils.timeframe import TimeFrame

class CompositeFactor(BaseFactor,ABC):
    """Holds the timeframe; subclasses set delay and memory and write calculate()."""
    
    def __init__(self,timeframe:TimeFrame):
        self._timeframe = timeframe

    @property
    def timeframe(self) -> TimeFrame:
        return self._timeframe