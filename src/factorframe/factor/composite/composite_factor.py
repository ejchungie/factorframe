"""CompositeFactor: base class for a factor that combines several factor columns into one.

Input: date, ticker, one column per sub-factor and, for the correlation and regression
composites, a `return` column. Output: date, ticker, factor."""
from abc import ABC
from factorframe.factor.base_factor import BaseFactor
from factorframe.utils.timeframe import TimeFrame

class CompositeFactor(BaseFactor, ABC):
    """Shared metadata and contract for composite factor strategies."""

    def __init__(self, timeframe: TimeFrame, delay: int, memory: int):
        if delay < 0:
            raise ValueError("delay must be non-negative")
        if memory < 1:
            raise ValueError("memory must be at least 1")
        self._timeframe = timeframe
        self._delay = delay
        self._memory = memory

    @property
    def timeframe(self) -> TimeFrame:
        return self._timeframe

    @property
    def factor_delay(self) -> int:
        return self._delay

    @property
    def factor_memory(self) -> int:
        return self._memory
