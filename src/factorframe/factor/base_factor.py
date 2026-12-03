"""BaseFactor: the contract every factor meets (timeframe, delay, memory, calculate)."""
from abc import ABC, abstractmethod
from pandas import DataFrame
from factorframe.utils.timeframe import TimeFrame

class BaseFactor(ABC):
    """A factor scores each ticker on each date.

    timeframe: the rebalance period the factor is built for.
    factor_delay: rows per ticker a value waits before use, so it is only used once it would have
        been known (e.g. a quarterly filing published a quarter later: delay 1).
    factor_memory: how many past periods the calculation needs.
    calculate(data) returns date, ticker, factor (FactorSchema)."""

    @property
    @abstractmethod
    def timeframe(self) -> TimeFrame:
        ...
    
    @property
    @abstractmethod
    def factor_delay(self) -> int:
        ...
    
    @property
    @abstractmethod
    def factor_memory(self) -> int:
        ...
    
    @abstractmethod
    def calculate(self,data: DataFrame) -> DataFrame:
        ...